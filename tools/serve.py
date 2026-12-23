"""Build public data and serve only web/, bound to localhost."""
import argparse
import shutil
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def build():
    dest = ROOT / 'web/data'
    dest.mkdir(parents=True, exist_ok=True)
    for name in ('guidelines.json', 'comparisons.json'):
        shutil.copyfile(ROOT / 'data' / name, dest / name)
    for name in ('law.json', '국가연구개발혁신법.txt'):
        shutil.copyfile(ROOT / 'data/normalized' / name, dest / name)


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--port', type=int, default=8765)
    p.add_argument('--build-only', action='store_true')
    a = p.parse_args()
    build()
    if not a.build_only:
        print(f'http://127.0.0.1:{a.port}', flush=True)
        ThreadingHTTPServer(('127.0.0.1', a.port), partial(SimpleHTTPRequestHandler, directory=str(ROOT / 'web'))).serve_forever()
