"""Build public data and serve only web/, bound to localhost."""
import argparse
import json
import shutil
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def build_library(dest):
    documents = []
    for source in sorted((ROOT / 'private/guideline-library').glob('*/document.json')):
        metadata = json.loads(source.read_text(encoding='utf-8'))['metadata']
        if source.parent.name != metadata['id']:
            raise ValueError(f'지침 판본 ID와 폴더가 다릅니다: {source.parent.name}')
        output = dest / 'library' / source.parent.name
        output.mkdir(parents=True, exist_ok=True)
        for name in ('document.json', 'document.txt'):
            shutil.copyfile(source.parent / name, output / name)
        documents.append(metadata)

    collected = {item['key'] for item in documents}
    sources = json.loads((ROOT / 'data/guideline-sources.json').read_text(encoding='utf-8'))
    ministries = json.loads((ROOT / 'data/ministries.json').read_text(encoding='utf-8'))
    index = {'documents': documents, 'ministries': ministries,
             'pending': [source for source in sources if source['key'] not in collected]}
    (dest / 'guideline-library.json').write_text(json.dumps(index, ensure_ascii=False) + '\n', encoding='utf-8')


def build():
    dest = ROOT / 'web/data'
    dest.mkdir(parents=True, exist_ok=True)
    for name in ('guidelines.json', 'comparisons.json'):
        shutil.copyfile(ROOT / 'data' / name, dest / name)
    for name in ('law.json', '국가연구개발혁신법.txt'):
        shutil.copyfile(ROOT / 'data/normalized' / name, dest / name)
    build_library(dest)


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--port', type=int, default=8765)
    p.add_argument('--build-only', action='store_true')
    a = p.parse_args()
    build()
    if not a.build_only:
        print(f'http://127.0.0.1:{a.port}', flush=True)
        ThreadingHTTPServer(('127.0.0.1', a.port), partial(SimpleHTTPRequestHandler, directory=str(ROOT / 'web'))).serve_forever()
