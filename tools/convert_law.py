"""Convert the official law body HTML; Python standard library only."""
import argparse
import hashlib
import json
import re
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE_URL = 'https://www.law.go.kr/LSW/lsInfoR.do?lsiSeq=290757&efYd=20261002&ancYnChk=0&chrClsCd=010202'


class LawParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.metadata = {}
        self.blocks = []
        self.buffer = None
        self.kind = None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == 'input' and a.get('id') in {'lsNm', 'lsId', 'lsiSeq', 'ancYd', 'efYd', 'ancNo', 'nwYnValue'}:
            self.metadata[a['id']] = a.get('value', '')
        if tag == 'p':
            cls = a.get('class', '')
            if cls.startswith('pty') or cls == 'gtit':
                self.buffer, self.kind = [], cls

    def handle_data(self, data):
        if self.buffer is not None:
            self.buffer.append(data)

    def handle_endtag(self, tag):
        if tag == 'p' and self.buffer is not None:
            text = re.sub(r'\s+', ' ', ''.join(self.buffer)).strip()
            if text:
                self.blocks.append({'kind': self.kind, 'text': text})
            self.buffer = None


def extract(raw):
    parser = LawParser()
    parser.feed(raw.decode('utf-8'))
    if parser.metadata.get('lsId') != '013774':
        raise ValueError('국가연구개발혁신법 원문이 아닙니다.')
    articles, supplements = [], []
    in_supplement = False
    for block in parser.blocks:
        if block['kind'] == 'pty3':
            in_supplement = True
        if in_supplement:
            supplements.append(block['text'])
        elif block['kind'] == 'pty1_p4':
            match = re.match(r'(제\d+조(?:의\d+)?)\(([^)]+)\)', block['text'])
            if not match:
                raise ValueError('조문 제목을 해석할 수 없습니다: ' + block['text'][:60])
            articles.append({'id': match[1], 'title': match[2], 'paragraphs': [block['text']]})
        elif articles and block['kind'].startswith('pty1'):
            articles[-1]['paragraphs'].append(block['text'])
    if len(articles) < 40 or not supplements:
        raise ValueError('조문 또는 부칙이 누락되었습니다. 원문 형식을 확인하세요.')
    return parser, articles, supplements


def convert(source, output, checked_on):
    raw = source.read_bytes()
    parser, articles, supplements = extract(raw)
    m = parser.metadata
    metadata = {'id': 'innovation-act-' + m['efYd'], 'title': m['lsNm'],
                'law_id': m['lsId'], 'version_id': m['lsiSeq'], 'promulgation_no': m['ancNo'],
                'effective_from': f"{m['efYd'][:4]}-{m['efYd'][4:6]}-{m['efYd'][6:]}",
                'promulgated_on': f"{m['ancYd'][:4]}-{m['ancYd'][4:6]}-{m['ancYd'][6:]}",
                'checked_on': checked_on,
                'source_url': f"https://www.law.go.kr/LSW/lsInfoR.do?lsiSeq={m['lsiSeq']}&efYd={m['efYd']}&ancYnChk=0&chrClsCd=010202",
                'source_reports_current': m.get('nwYnValue') == 'Y',
                'source_sha256': hashlib.sha256(raw).hexdigest(),
                'article_count': len(articles), 'supplement_heading_count': sum(b['kind'] == 'pty3' for b in parser.blocks),
                'scope_note': '법률 본문과 제공된 부칙. 시행령·시행규칙·고시 및 기관 지침은 별도 수집 대상.'}
    output.mkdir(parents=True, exist_ok=True)
    def write_json(name, obj):
        (output / name).write_text(json.dumps(obj, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    write_json('law.json', {'metadata': metadata, 'articles': articles, 'supplements': supplements})
    header = f"{m['lsNm']}\n[시행 {metadata['effective_from']}] [법률 제{m['ancNo']}호]\n출처: {metadata['source_url']}\n확인일: {checked_on}\n\n"
    (output / '국가연구개발혁신법.txt').write_text(header + '\n\n'.join(b['text'] for b in parser.blocks) + '\n', encoding='utf-8')
    print(f"Converted {len(articles)} articles, {metadata['supplement_heading_count']} supplements to {output}")


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--source', type=Path, default=ROOT / 'data/raw/law-body.html')
    p.add_argument('--output', type=Path, default=ROOT / 'data/normalized')
    p.add_argument('--checked-on', default='2026-12-23', help='원문을 실제 확인한 날짜 (재변환 시 갱신하지 않음)')
    args = p.parse_args()
    convert(args.source, args.output, args.checked_on)
