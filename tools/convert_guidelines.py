"""Build the local guideline library from official HTML and extracted HWP text."""
import argparse
from datetime import date
import hashlib
import json
from pathlib import Path
import re
from urllib.parse import parse_qs, urljoin, urlsplit

if __package__:
    from .convert_law import LawParser, ROOT
else:
    from convert_law import LawParser, ROOT

SOURCES = ROOT / 'data/guideline-sources.json'
RAW = ROOT / 'private/guideline-collection'
LIBRARY = ROOT / 'private/guideline-library'
ARTICLE = re.compile(r'^(제\s*\d+\s*조(?:\s*의\s*\d+)*)(?:\s*\(((?:[^()]|\([^()]*\))*)\))?')
CHAPTER = re.compile(r'^제\s*\d+\s*(?:편|장|절|관)\s')
ANNEX = re.compile(r'^\[\s*(?:별표|별지|별첨)\s*(?:제\s*)?\d+')
EFFECTIVE = re.compile(r'\[시행\s*(\d{4})\.\s*(\d{1,2})\.\s*(\d{1,2})\.\]\s*\[([^,\]]+)')


def write_json(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


class GuidelineParser(LawParser):
    def __init__(self, body_url):
        super().__init__()
        self.body_url = body_url
        self.attachments = []
        self.attachment_title = None
        self.download_url = None
        self.article_controls = 0

    def handle_starttag(self, tag, attrs):
        super().handle_starttag(tag, attrs)
        a = dict(attrs)
        if tag == 'input':
            if a.get('id') in {'admRulSeq', 'schlPubRulSeq'}:
                self.metadata[a['id']] = a.get('value')
            if a.get('name') == 'joNoList' and a.get('id', '').startswith('Y'):
                self.article_controls += 1
        if tag == 'a':
            if a.get('onclick', '').startswith('bylInfoDiv('):
                self.attachment_title = []
            href = a.get('href', '')
            if self.attachments and href.startswith('flDownload.do?'):
                self.download_url = urljoin(self.body_url, href)
        if tag == 'img':
            kind = {'PDF파일 다운로드': 'pdf_url', 'HWP파일 다운로드': 'hwp_url'}.get(a.get('alt'))
            if kind and self.download_url:
                self.attachments[-1][kind] = self.download_url
            src = a.get('src', '')
            if self.buffer is not None and src.startswith('/LSW/flDownload.do?'):
                self.buffer.append(f' [원문 이미지: {urljoin(self.body_url, src)}] ')
        if tag == 'br' and self.buffer is not None:
            self.buffer.append(' ')

    handle_startendtag = handle_starttag

    def handle_data(self, data):
        super().handle_data(data)
        if self.attachment_title is not None:
            self.attachment_title.append(data)

    def handle_endtag(self, tag):
        super().handle_endtag(tag)
        if tag == 'a':
            if self.attachment_title is not None:
                title = ' '.join(''.join(self.attachment_title).split())
                # Law pages have an icon-only toggle before the named annex
                # link. The toggle is not a separate attachment.
                if title:
                    self.attachments.append({'title': title})
                self.attachment_title = None
            self.download_url = None


def read_html(source, raw):
    html = raw.decode('utf-8-sig')
    parser = GuidelineParser(source['body_url'])
    parser.feed(html)
    expected = parse_qs(urlsplit(source['body_url']).query)
    for key in ('admRulSeq', 'schlPubRulSeq', 'lsiSeq'):
        if key in expected and parser.metadata.get(key) != expected[key][0]:
            raise ValueError(f'원문 판본 번호가 다릅니다: {key}')
    if parser.metadata.get('lsNm') != source['title']:
        raise ValueError('원문 제목이 다릅니다.')
    header = EFFECTIVE.search(html)
    if not header:
        raise ValueError('시행일을 원문에서 찾을 수 없습니다.')
    effective_from = date(*map(int, header.groups()[:3])).isoformat()
    return parser, effective_from, header[4].strip()


def split_blocks(blocks):
    articles, supplements, inline_annexes = [], [], []
    section = None
    for block in blocks:
        text, kind = block['text'], block['kind']
        if ANNEX.match(text) and kind == 'text':
            inline_annexes.append({'title': text, 'paragraphs': []})
        elif inline_annexes:
            inline_annexes[-1]['paragraphs'].append(text)
        elif kind == 'pty3' or re.match(r'^부\s*칙(?:\s|[<(]|$)', text):
            supplements.append({'heading': text, 'paragraphs': []})
        elif supplements:
            supplements[-1]['paragraphs'].append(text)
        elif kind != 'text' and not kind.startswith('pty1') and kind != 'gtit':
            continue
        elif CHAPTER.match(text):
            section = text
        else:
            match = ARTICLE.match(text) if kind in {'pty1_p4', 'text'} else None
            if match:
                title = match[2]
                if title is None and kind == 'text':
                    title = text[match.end():].split('[', 1)[0].strip(' |')
                article = {'id': re.sub(r'\s+', '', match[1]), 'title': title or '', 'paragraphs': [text]}
                if section:
                    article['section'] = section
                articles.append(article)
            elif articles:
                articles[-1]['paragraphs'].append(text)
    ids = {a['id'] for a in articles}
    if not ids or len(ids) != len(articles):
        raise ValueError('조문이 없거나 번호가 중복됩니다.')
    return articles, supplements, inline_annexes


def enrich_attachments(attachments, raw_dir):
    for attachment in attachments:
        attachment['status'] = '원문 링크'
        pdf = None
        if attachment.get('pdf_url'):
            pdf_id = parse_qs(urlsplit(attachment['pdf_url']).query)['flSeq'][0]
            pdf = raw_dir / 'assets' / f'{pdf_id}.pdf'
        if pdf is None or not pdf.is_file():
            if attachment.get('hwp_url'):
                file_id = parse_qs(urlsplit(attachment['hwp_url']).query)['flSeq'][0]
                hwp = raw_dir / 'assets' / f'{file_id}.hwp'
                text = hwp.with_suffix('.hwp.txt')
                if hwp.is_file() and text.is_file():
                    attachment['paragraphs'] = text.read_text(encoding='utf-8').splitlines()
                    attachment['source_sha256'] = hashlib.sha256(hwp.read_bytes()).hexdigest()
                    attachment['status'] = '텍스트 수록'
            continue
        from pypdf import PdfReader

        try:
            pages = [page.extract_text(extraction_mode='layout').rstrip() for page in PdfReader(pdf).pages]
        except Exception as exc:
            print(f'별표 PDF 읽기 실패 {pdf.name}: {exc}')
            attachment['status'] = 'PDF 확인 필요'
            continue
        attachment['pages'] = pages
        attachment['source_sha256'] = hashlib.sha256(pdf.read_bytes()).hexdigest()
        attachment['status'] = '텍스트 수록' if all(p.strip() for p in pages) else '이미지·빈 페이지 확인 필요'


def convert(source, raw_dir, output, checked_on):
    key = source['key']
    if 'body_url' in source:
        path = raw_dir / f'{key}.html'
        raw = path.read_bytes()
        parser, effective_from, version = read_html(source, raw)
        blocks = parser.blocks
        attachments = parser.attachments
    else:
        path = raw_dir / f'{key}.hwp'
        raw = path.read_bytes()
        lines = path.with_suffix('.hwp.txt').read_text(encoding='utf-8-sig').splitlines()
        if source['title'].replace(' ', '') not in ''.join(''.join(lines[:40]).split()):
            raise ValueError('한글 원문 제목이 다릅니다.')
        blocks = [{'kind': 'text', 'text': line.strip()} for line in lines if line.strip()]
        if floating := source.get('floating_annex'):
            # HWP anchors this table before the paragraph with its displayed heading.
            heading = next((i for i, b in enumerate(blocks) if b['text'].startswith(floating['heading_prefix'])), None)
            row = next((i for i, b in enumerate(blocks) if ' '.join(b['text'].split()) == floating['first_row']), None)
            if heading is None or row is None:
                raise ValueError('한글 별표의 제목이나 표 머리글을 찾을 수 없습니다.')
            if row < heading:
                blocks.insert(row, blocks.pop(heading))
        effective_from = source['effective_from']
        version = f'{effective_from} 판본'
        attachments = []
    articles, supplements, inline_annexes = split_blocks(blocks)
    if 'body_url' in source and len(articles) != parser.article_controls:
        raise ValueError(f'원문 조문 수 불일치: {len(articles)}/{parser.article_controls}')
    if any(not annex['paragraphs'] for annex in inline_annexes):
        raise ValueError('본문에 표시된 별표·서식의 내용을 찾을 수 없습니다.')
    enrich_attachments(attachments, raw_dir)
    attachments.extend({**annex, 'status': '본문 텍스트 수록'} for annex in inline_annexes)
    document_id = f'{key}-{effective_from}'
    metadata = {**source, 'id': document_id, 'effective_from': effective_from, 'version': version,
                'checked_on': checked_on, 'source_sha256': hashlib.sha256(raw).hexdigest(),
                'article_count': len(articles), 'supplement_count': len(supplements),
                'attachment_count': len(attachments), 'review_status': 'draft'}
    dest = output / document_id
    dest.mkdir(parents=True, exist_ok=True)
    (dest / f'original{path.suffix}').write_bytes(raw)
    write_json(dest / 'document.json', {'metadata': metadata, 'articles': articles,
               'supplements': supplements, 'attachments': attachments})
    header = [source['title'], f'시행 {effective_from} · {version}', source['source_url'], f'원문 확인 {checked_on}']
    lines = header + [block['text'] for block in blocks]
    for attachment in parser.attachments if 'body_url' in source else []:
        lines.extend([attachment['title'], attachment.get('pdf_url') or attachment.get('hwp_url') or source['source_url']])
        lines.extend(attachment.get('paragraphs', []))
        for number, page in enumerate(attachment.get('pages', []), start=1):
            lines.extend([f'{number}쪽', page or '[본문 이미지 또는 빈 페이지. 공식 별표 PDF 참조]'])
    (dest / 'document.txt').write_text('\n\n'.join(lines) + '\n', encoding='utf-8')
    print(f'{document_id}: 조문 {len(articles)}, 부칙 {len(supplements)}, 별표·서식 {len(attachments)}')


def main():
    arg_parser = argparse.ArgumentParser(description=__doc__)
    arg_parser.add_argument('--source-dir', type=Path, default=RAW)
    arg_parser.add_argument('--output', type=Path, default=LIBRARY)
    arg_parser.add_argument('--checked-on', type=date.fromisoformat, required=True)
    arg_parser.add_argument('--key', nargs='+', help='지정한 문서 키만 변환')
    args = arg_parser.parse_args()
    failures = []
    sources = json.loads(SOURCES.read_text(encoding='utf-8'))
    if args.key:
        invalid = set(args.key) - {source['key'] for source in sources}
        if invalid:
            arg_parser.error('등록되지 않은 문서 키: ' + ', '.join(sorted(invalid)))
        sources = [source for source in sources if source['key'] in args.key]
    for source in sources:
        try:
            convert(source, args.source_dir, args.output, args.checked_on.isoformat())
        except (OSError, ValueError, ImportError) as exc:
            failures.append(source['key'])
            print(f'{source["key"]}: {exc}')
    if failures:
        raise SystemExit('변환 확인 필요: ' + ', '.join(failures))


if __name__ == '__main__':
    main()
