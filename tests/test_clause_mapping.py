from copy import deepcopy
import json
from pathlib import Path
import unittest

from tools.clause_mapping import (apply_reviews, candidate, digest, direct_candidates,
                                 make_index, related_candidates, resolve)
from tools.prepare_clause_mapping import render, validate

ROOT = Path(__file__).resolve().parents[1]


def record(key, version, articles, structured=True, attachments=None):
    metadata = {'key': key, 'id': key + '-' + version, 'title': key,
                'source_url': 'https://example.org/' + key, 'effective_from': '2026-01-01',
                'checked_on': '2026-12-25', 'source_sha256': digest(key + version)}
    if structured:
        metadata['body_url'] = metadata['source_url']
    return {'metadata': metadata, 'articles': articles, 'supplements': [], 'attachments': attachments or []}


def article(number, *lines):
    return {'id': f'제{number}조', 'title': '표본', 'paragraphs': list(lines)}


class ClauseAddressTests(unittest.TestCase):
    def test_versioned_addresses_are_stable_and_hierarchical(self):
        a = article(13, '제13조(표본) ① 첫 항', '1. 첫 호', '가. 첫 목', '② 둘째 항', '1. 다른 항의 첫 호')
        r = record('innovation-act', 'v1', [a])
        first = make_index([r])
        self.assertEqual(first, make_index([deepcopy(r)]))
        base = 'urn:ra:innovation-act-v1:art:13'
        self.assertIn(base + ':para:1:item:1', first['nodes'])
        self.assertIn(base + ':para:2:item:1', first['nodes'])
        self.assertEqual(first['nodes'][base + ':para:2:item:1']['parent_id'], base + ':para:2')
        other = record('innovation-act', 'v2', [a])
        self.assertFalse(set(first['nodes']) & set(make_index([other])['nodes']))

    def test_hwp_table_markers_are_not_legal_paragraph_numbers(self):
        r = record('hwp', 'v1', [article(10, '제10조 | 항목', '❶ 표 내용', '1. 표 안 목록')], structured=False,
                   attachments=[{'title': '[별표 1] 표', 'paragraphs': ['회의비 | 식비']}])
        index = make_index([r])
        self.assertFalse(any(n['kind'] in {'paragraph', 'item'} for n in index['nodes'].values()))
        self.assertIn('urn:ra:hwp-v1:annex:table:1:block:1', index['nodes'])

    def test_ambiguous_selector_fails_instead_of_picking_first(self):
        index = make_index([record('doc', 'v1', [article(1, '내용'), article(2, '내용')])])
        with self.assertRaises(ValueError):
            resolve(index, {'document_key': 'doc', 'kind': 'article'})

    def test_repeated_paragraph_marker_is_not_assigned_to_previous_paragraph(self):
        index = make_index([record('doc', 'v1', [article(1, '① 첫 항', '② 둘째 항', '① 표 안에서 다시 시작')])])
        repeated = index['nodes']['urn:ra:doc-v1:art:1:block:3']
        self.assertTrue(repeated['structure_uncertain'])
        self.assertIsNone(repeated['semantic_parent'])
        self.assertEqual(repeated['parent_id'], 'urn:ra:doc-v1:art:1')


class MappingCandidateTests(unittest.TestCase):
    def setUp(self):
        self.base = record('innovation-act', 'v1', [article(13, '제13조(표본) ④ 사용 기준')])

    def test_direct_reference_alias_and_range_are_not_confirmed(self):
        source = record('source', 'v1', [article(1,
            '「국가연구개발혁신법」(이하 "법"이라 한다) 제13조제4항에 따른다.',
            '법 제13조부터 제18조까지를 확인한다.')])
        index = make_index([self.base, source])
        edges, unresolved = direct_candidates(index, [self.base, source])
        self.assertTrue(edges)
        self.assertTrue(all(e['review_status'] == 'pending' for e in edges))
        self.assertTrue(any(e['to_id'].endswith(':art:13:para:4') for e in edges))
        self.assertTrue(any('reference_range_needs_review' in e['flags'] for e in edges))
        self.assertFalse(unresolved)

    def test_same_law_can_refer_to_a_different_nearby_law(self):
        source = record('source', 'v1', [article(1,
            '「국가연구개발혁신법」(이하 "법"이라 한다)을 확인한다.',
            '「민법」과 같은 법 제13조를 확인한다.')])
        index = make_index([self.base, source])
        edges, unresolved = direct_candidates(index, [self.base, source])
        self.assertFalse(edges)
        self.assertEqual(unresolved[0]['reason'], 'local_anaphora_requires_document_context')

    def test_missing_target_is_retained_for_review(self):
        source = record('source', 'v1', [article(1, '「국가연구개발혁신법」 제99조에 따른다.')])
        index = make_index([self.base, source])
        edges, unresolved = direct_candidates(index, [self.base, source])
        self.assertFalse(edges)
        self.assertEqual(unresolved[0]['reason'], 'baseline_article_missing')

    def test_no_keyword_overlap_does_not_force_a_mapping(self):
        source = record('source', 'v1', [{'id': '제1조', 'title': '정원', 'paragraphs': ['정원 인사 배치']}])
        index = make_index([self.base, source])
        self.assertEqual(related_candidates(index), [])

    def test_human_review_survives_and_changed_evidence_needs_recheck(self):
        source = record('source', 'v1', [article(1, '원문')])
        index = make_index([self.base, source])
        sid, tid = 'urn:ra:source-v1:art:1', 'urn:ra:innovation-act-v1:art:13'
        edge = candidate(index, sid, tid, 'content_related', [sid], 'test')
        review = {'candidate_id': edge['id'], 'decision': 'confirmed', 'reviewer': 'fixture-reviewer',
                  'note': '표본 테스트용 검토', 'evidence_fingerprint': edge['evidence_fingerprint']}
        self.assertEqual(apply_reviews([edge], [review]), [])
        self.assertEqual(edge['review_status'], 'confirmed')
        edge['evidence_fingerprint'] = digest('changed')
        apply_reviews([edge], [review])
        self.assertEqual(edge['review_status'], 'needs_recheck')
        self.assertEqual(apply_reviews([], [review]), [edge['id']])


class PreparedDataTests(unittest.TestCase):
    def test_public_data_is_consistent_and_has_no_full_text(self):
        catalog = json.loads((ROOT / 'data/clause-catalog.json').read_text(encoding='utf-8'))
        mappings = json.loads((ROOT / 'data/clause-mappings.json').read_text(encoding='utf-8'))
        validate(catalog, mappings)
        self.assertEqual(len(catalog['documents']), 29)
        self.assertTrue(all('text' not in n for n in catalog['nodes'].values()))
        self.assertEqual((ROOT / 'docs/clause-mapping.md').read_text(encoding='utf-8'), render(catalog, mappings))
        questions = {q['id']: q for q in mappings['questions']}
        attendee = questions['meeting-attendee-eligibility']
        self.assertIn('해당 과제 참여 여부', attendee['must_keep_separate'])
        self.assertIn('수행기관과 동일 기관 소속 여부', attendee['must_keep_separate'])
        self.assertTrue(any(':art:25-2:para:6' in nid for nid in attendee['evidence_node_ids']))
        self.assertTrue(all(q['answer_status'] == 'requires_project_context_and_review' for q in questions.values()))


if __name__ == '__main__':
    unittest.main()
