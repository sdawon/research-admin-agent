"""Download the version-pinned official sources listed in data/guideline-sources.json."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
from urllib.parse import parse_qs, urlsplit
from urllib.request import Request, urlopen

from convert_guidelines import RAW, SOURCES, read_html

HWP_SIGNATURE = bytes.fromhex('d0cf11e0a1b11ae1')


def download(url, referer):
    request = Request(url, headers={'User-Agent': 'Mozilla/5.0', 'Referer': referer})
    with urlopen(request, timeout=25) as response:
        return response.read()


def fetch_source(source, directory):
    key = source['key']
    if 'body_url' not in source:
        path = directory / f'{key}.hwp'
        if not path.is_file() or not path.read_bytes().startswith(HWP_SIGNATURE):
            raw = download(source['attachment_url'], source['source_url'])
            if not raw.startswith(HWP_SIGNATURE):
                raise ValueError(f'{key}: 한글 원문 형식이 다릅니다.')
            path.write_bytes(raw)
        return []

    path = directory / f'{key}.html'
    if path.is_file():
        try:
            parser, _, _ = read_html(source, path.read_bytes())
            return parser.attachments
        except ValueError:
            pass
    raw = download(source['body_url'], source['source_url'])
    parser, _, _ = read_html(source, raw)
    path.write_bytes(raw)
    return parser.attachments


def fetch_attachment(attachment, referer, directory):
    for file_type, signature in (('pdf', b'%PDF'), ('hwp', HWP_SIGNATURE)):
        url = attachment.get(f'{file_type}_url')
        if not url:
            continue
        file_id = parse_qs(urlsplit(url).query)['flSeq'][0]
        path = directory / f'{file_id}.{file_type}'
        try:
            if path.is_file() and path.read_bytes().startswith(signature):
                return True
            raw = download(url, referer)
            if raw.startswith(signature):
                path.write_bytes(raw)
                return True
        except OSError as exc:
            print(f'{path.name}: {exc}')
    print(f'첨부 확인 필요: {attachment["title"]}')
    return False


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source-dir', type=Path, default=RAW)
    parser.add_argument('--key', nargs='+', help='지정한 문서 키만 다운로드')
    args = parser.parse_args()
    sources = json.loads(SOURCES.read_text(encoding='utf-8'))
    if args.key:
        invalid = set(args.key) - {source['key'] for source in sources}
        if invalid:
            parser.error('등록되지 않은 문서 키: ' + ', '.join(sorted(invalid)))
        sources = [source for source in sources if source['key'] in args.key]

    assets = args.source_dir / 'assets'
    assets.mkdir(parents=True, exist_ok=True)
    readings, files = {}, {}
    errors = []
    with ThreadPoolExecutor(max_workers=6) as pool:
        for source in sources:
            readings[pool.submit(fetch_source, source, args.source_dir)] = source
        for reading, source in readings.items():
            try:
                attachments = reading.result()
            except (OSError, ValueError) as exc:
                errors.append(source['key'])
                print(f'{source["key"]}: {exc}')
                continue
            print(f'{source["key"]}: 원문 확보, 별표·서식 {len(attachments)}건')
            for attachment in attachments:
                url = attachment.get('pdf_url') or attachment.get('hwp_url')
                file_id = parse_qs(urlsplit(url).query)['flSeq'][0] if url else None
                files.setdefault(file_id or attachment['title'], (attachment, source['source_url']))
        checks = [pool.submit(fetch_attachment, attachment, referer, assets) for attachment, referer in files.values()]
        ready = sum(check.result() for check in checks)
        print(f'별표·서식 원문 확보: {ready}/{len(checks)}')
    if errors or ready != len(checks):
        raise SystemExit('원문 또는 첨부파일 확보 상태를 확인하세요.')


if __name__ == '__main__':
    main()
