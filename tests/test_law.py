import hashlib
import json
import unittest
from pathlib import Path
from tools.convert_law import extract

ROOT = Path(__file__).resolve().parents[1]


class ConversionTests(unittest.TestCase):
    def test_source_coverage_and_version(self):
        raw = (ROOT / 'data/raw/law-body.html').read_bytes()
        parser, articles, supplements = extract(raw)
        result = json.loads((ROOT / 'data/normalized/law.json').read_text(encoding='utf-8'))
        self.assertEqual(result['metadata']['source_sha256'], hashlib.sha256(raw).hexdigest())
        self.assertEqual(parser.metadata['efYd'], '20261002')
        self.assertEqual(parser.metadata['nwYnValue'], 'Y')
        self.assertEqual(len(articles), 42)
        self.assertEqual(len({a['id'] for a in articles}), 42)
        self.assertEqual(articles, result['articles'])
        self.assertEqual(supplements, result['supplements'])
        self.assertEqual(sum(b['kind'] == 'pty3' for b in parser.blocks), 10)
        self.assertTrue(any('21857' in x for x in supplements))
        self.assertTrue(any('경과조치' in x for x in supplements))
        text = (ROOT / 'data/normalized/국가연구개발혁신법.txt').read_text(encoding='utf-8')
        for block in parser.blocks:
            self.assertIn(block['text'], text)

    def test_wrong_or_empty_source_is_rejected(self):
        with self.assertRaises(ValueError):
            extract(b'<html>not a law</html>')


if __name__ == '__main__':
    unittest.main()
