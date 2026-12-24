from copy import deepcopy
from datetime import date
import json
from pathlib import Path
import unittest

from tools.build_guideline_map import find_references, partition, render

ROOT = Path(__file__).resolve().parents[1]


class GuidelineDirectoryTests(unittest.TestCase):
    def setUp(self):
        self.snapshot = json.loads((ROOT / 'data/guideline-map.json').read_text(encoding='utf-8'))

    def test_ministries_and_documents_are_partitioned_once(self):
        sources = json.loads((ROOT / 'data/guideline-sources.json').read_text(encoding='utf-8'))
        basis = json.loads((ROOT / 'data/ministries.json').read_text(encoding='utf-8'))
        s = self.snapshot['sections']
        self.assertEqual([m['name'] for m in s['ministries']], basis['ministries'])
        keys = s['common'] + s['institutions'] + [k for m in s['ministries'] for k in m['documents']]
        self.assertEqual(len(keys), len(set(keys)))
        self.assertEqual(set(keys), {'innovation-act'} | {source['key'] for source in sources})
        self.assertEqual(s, partition(self.snapshot['documents'], basis))
        self.assertEqual(set(s['common']), {'innovation-act', 'innovation-decree', 'innovation-rule', 'rnd-costs'})
        for document in self.snapshot['documents']:
            date.fromisoformat(document['effective_from'])
            date.fromisoformat(document['checked_on'])
            self.assertTrue(document['source_url'].startswith('https://'))

    def test_duplicate_or_unknown_ministry_is_rejected(self):
        basis = deepcopy(self.snapshot['basis'])
        basis['ministries'].append(basis['ministries'][0])
        with self.assertRaises(ValueError):
            partition(self.snapshot['documents'], basis)
        documents = deepcopy(self.snapshot['documents'])
        next(d for d in documents if d.get('ministry'))['ministry'] = '未登録'
        with self.assertRaises(ValueError):
            partition(documents, self.snapshot['basis'])

    def test_enforcement_decree_does_not_also_match_act(self):
        targets = [{'key': 'act', 'title': '국가연구개발혁신법'},
                   {'key': 'decree', 'title': '국가연구개발혁신법 시행령'}]
        doc = {'metadata': {'key': 'example'},
               'articles': [{'id': '제1조', 'paragraphs': ['「국가연구개발혁신법 시행령」을 참조한다.']}],
               'supplements': [{'paragraphs': ['국가연구개발혁신법']} ]}
        self.assertEqual(find_references(doc, targets), [{'target_key': 'decree', 'locations': ['제1조']}])
        doc['articles'][0]['paragraphs'].append('「국가연구개발혁신법」도 참조한다.')
        self.assertEqual({r['target_key'] for r in find_references(doc, targets)}, {'act', 'decree'})

    def test_references_resolve_and_directory_matches_snapshot(self):
        targets = {t['key'] for t in self.snapshot['reference_targets']}
        self.assertEqual(len(targets), len(self.snapshot['reference_targets']))
        for key in ('innovation-decree', 'innovation-rule'):
            target = next(t for t in self.snapshot['reference_targets'] if t['key'] == key)
            self.assertTrue(target['collected'])
            self.assertIn(key, {d['key'] for d in self.snapshot['documents']})
        for document in self.snapshot['documents']:
            for citation in document['citations']:
                self.assertIn(citation['target_key'], targets)
                self.assertNotEqual(citation['target_key'], document['key'])
                self.assertTrue(citation['locations'])
        environment = next(d for d in self.snapshot['documents'] if d['key'] == 'environment')
        costs = next(r for r in environment['citations'] if r['target_key'] == 'rnd-costs')
        self.assertIn('제31조', costs['locations'])
        self.assertEqual((ROOT / 'docs/guideline-map.md').read_text(encoding='utf-8'), render(self.snapshot))


if __name__ == '__main__':
    unittest.main()
