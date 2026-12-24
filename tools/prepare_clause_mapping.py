"""Build local full-text clause index and public, unconfirmed mapping candidates."""
import argparse
from collections import Counter
from copy import deepcopy
import json
from pathlib import Path

if __package__:
    from .build_guideline_map import ROOT, load_documents
    from .clause_mapping import RELATIONS, digest, make_index, resolve, candidate, direct_candidates, related_candidates, apply_reviews
else:
    from build_guideline_map import ROOT, load_documents
    from clause_mapping import RELATIONS, digest, make_index, resolve, candidate, direct_candidates, related_candidates, apply_reviews

LOCAL = ROOT / 'private/clause-index.json'
CATALOG = ROOT / 'data/clause-catalog.json'
MAPPINGS = ROOT / 'data/clause-mappings.json'
REPORT = ROOT / 'docs/clause-mapping.md'
PILOT = ROOT / 'data/clause-pilot.json'
REVIEWS = ROOT / 'data/clause-mapping-reviews.json'
LABELS = {'direct_citation': '직접 인용 후보', 'delegation_or_mutatis_mutandis': '위임·준용 후보', 'content_related': '내용상 관련 후보'}


def write(path, data, compact=False):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=None if compact else 2) + '\n', encoding='utf-8')


def make_catalog(index, mappings):
    used = {n['id'] for n in index['nodes'].values() if n['kind'] == 'article'}
    for edge in mappings['candidates']:
        used.update([edge['from_id'], edge['to_id'], *edge['evidence_node_ids']])
    for entry in mappings['unresolved_references']:
        used.add(entry['evidence_node_id'])
    for question in mappings['questions']:
        used.update(question['evidence_node_ids'])
    pending = list(used)
    while pending:
        parent = index['nodes'][pending.pop()]['parent_id']
        if parent and parent not in used:
            used.add(parent)
            pending.append(parent)
    nodes = {nid: {k: v for k, v in index['nodes'][nid].items() if k != 'text'} for nid in sorted(used)}
    return {'schema_version': 1, 'documents': index['documents'], 'addressed_node_count': len(index['nodes']),
            'node_kind_counts': dict(Counter(n['kind'] for n in index['nodes'].values())),
            'published_node_count': len(nodes), 'nodes': nodes,
            'note': '전체 원문 색인은 private/clause-index.json에 보관한다. 공개 카탈로그에는 모든 조문과 후보·질문이 참조한 세부 노드 및 상위 노드의 주소·위치·해시만 담는다.'}


def validate(catalog, mappings):
    nodes = catalog['nodes']
    docs = {d['id']: d for d in catalog['documents']}
    ids = [edge['id'] for edge in mappings['candidates']]
    if len(set(ids)) != len(ids):
        raise ValueError('후보 ID 중복')
    for node in nodes.values():
        if node['document_id'] not in docs or (node['parent_id'] and node['parent_id'] not in nodes):
            raise ValueError('조문 문서·상위 주소 연결 오류')
    for edge in mappings['candidates']:
        if edge['relation'] not in RELATIONS or edge['from_id'] == edge['to_id']:
            raise ValueError('연결 종류·자기 연결 오류')
        for nid in (edge['from_id'], edge['to_id'], *edge['evidence_node_ids']):
            if nid not in nodes:
                raise ValueError('후보 근거 주소 누락: ' + nid)
        if edge['review_status'] not in {'pending', 'confirmed', 'rejected', 'needs_recheck'}:
            raise ValueError('검토 상태 오류')
        hashes = [docs[nodes[nid]['document_id']]['source_sha256'] + ':' + nodes[nid]['text_sha256']
                  for nid in [edge['from_id'], edge['to_id'], *edge['evidence_node_ids']]]
        if digest('|'.join(hashes)) != edge['evidence_fingerprint']:
            raise ValueError('후보의 원문·근거 fingerprint 불일치')
    for entry in mappings['unresolved_references']:
        if entry['evidence_node_id'] not in nodes:
            raise ValueError('미해결 인용의 원문 주소 누락')
    for nid in mappings['unmatched_articles']:
        if nid not in nodes or nodes[nid]['kind'] != 'article':
            raise ValueError('미매칭 조문 주소 오류')
    reviews = json.loads(REVIEWS.read_text(encoding='utf-8'))['reviews']
    expected = deepcopy(mappings['candidates'])
    for edge in expected:
        edge['review_status'] = 'pending'
        edge.pop('review', None)
    orphans = apply_reviews(expected, reviews)
    if orphans != mappings['orphan_review_ids'] or any(
        (a['review_status'], a.get('review')) != (b['review_status'], b.get('review'))
        for a, b in zip(expected, mappings['candidates'])
    ):
        raise ValueError('검토 파일을 반영해 후보를 다시 생성하세요.')
    for question in mappings['questions']:
        if question['answer_status'] != 'requires_project_context_and_review':
            raise ValueError('파일럿 질문을 확정 답변으로 표시할 수 없습니다.')
        for nid in question['evidence_node_ids']:
            if nid not in nodes:
                raise ValueError('질문 근거 주소 누락')


def render(catalog, mappings):
    counts = Counter(e['relation'] for e in mappings['candidates'])
    states = Counter(e['review_status'] for e in mappings['candidates'])
    nodes = catalog['nodes']
    docs = {d['id']: d for d in catalog['documents']}
    articles = [n for n in nodes.values() if n['kind'] == 'article']
    lines = ['# 조문 주소와 혁신법 매칭 준비', '',
             f"수집 판본 {len(docs)}개 문서의 {len(articles):,}개 조문과 항·호·목·별표·서식·원문 블록에 총 {catalog['addressed_node_count']:,}개 주소를 부여했다.", '',
             '## 주소 규칙', '',
             '- `urn:ra:<문서판본ID>:art:13` — 제13조. 가지 조문은 `art:25-2`처럼 구분한다.',
             '- `:para:4:item:1` — 원문 구조로 확인한 제4항제1호. 항 없는 조문의 호는 조문 바로 아래에 둔다.',
             '- `:annex:table:2:page:1` — 별표 2의 PDF 1쪽. 별지서식은 `annex:form:1`이다.',
             '- `:art:10:block:44` — 해당 보관 판본의 추출 텍스트 블록. 정식 제44항이라는 뜻이 아니다.',
             '- 같은 판본·같은 추출 구조의 주소는 재생성해도 동일하다. 원문/본문 해시로 변경을 감지한다. 추출기의 블록 구분이 바뀌면 주소·근거를 재검토한다.',
             '- HWP 표·목록은 항·호로 자동 확정하지 않는다. 부칙의 순번과 PDF 쪽수도 법적 조문 번호와 구분한다.', '',
             '## 연결 후보와 검토 상태', '',
             '| 종류 | 후보 수 | 의미 |', '| --- | ---: | --- |',
             f"| 직접 인용 | {counts['direct_citation']} | 법령명 또는 문서에서 정의한 약칭 뒤의 조문 번호를 추출. 범위·약칭·대상 판본은 검토 필요 |",
             f"| 위임·준용 | {counts['delegation_or_mutatis_mutandis']} | 근거를 연결한 초기 검토 표본. 적용 조건 확인 필요 |",
             f"| 내용상 관련 | {counts['content_related']} | 단어 겹침 기반 추천 및 회의비 표본. 법적 동등성·우선순위 확정이 아님 |", '',
             f"검토 상태: {dict(sorted(states.items()))}. 후보가 없는 비기준 조문은 **미매칭 {len(mappings['unmatched_articles'])}개**로 남긴다. 미매칭은 규정 없음과 다르다.", '',
             f"자동 연결하지 못한 참조 {len(mappings['unresolved_references'])}건, 현재 후보에서 찾지 못한 검토 기록 {len(mappings['orphan_review_ids'])}건도 따로 보존한다. 범위 인용은 `reference_range_needs_review`로 표시하며 시작 조항 후보만 생성하는 경우가 있다.", '',
             '자동 추출과 추천 결과는 모두 `pending`으로 시작한다. 검토자는 별도 검토 파일에 후보 ID, `confirmed` 또는 `rejected`, 검토자, 메모와 현재 근거 fingerprint를 기록한다. 재생성해도 검토를 보존하며 근거가 달라지면 `needs_recheck`로 돌린다. 검토자가 확인한 연결도 특정 과제에 적용을 확정한 것과는 별도다.', '',
             '## 혁신법 제13조에서 시작하는 회의비 표본', '',
             '| 출발 조항 | 대상 | 연결 종류 | 검토 |', '| --- | --- | --- | --- |']
    for edge in mappings['candidates']:
        if edge['method'] != 'pilot_seed':
            continue
        source, target = nodes[edge['from_id']], nodes[edge['to_id']]
        sd, td = docs[source['document_id']], docs[target['document_id']]
        lines.append(f"| [{sd['title']} · {source['locator']}]({sd['source_url']}) | [{td['title']} · {target['locator']}]({td['source_url']}) | {LABELS[edge['relation']]} | {edge['review_status']} |")
    lines.extend(['', '## 사용자 질문을 이용한 검증 준비', ''])
    for question in mappings['questions']:
        lines.extend(['### ' + question['question'], '', '**추가로 확인할 정보:** ' + ' / '.join(question['required_context']), '',
                      '**구분할 개념:** ' + ' / '.join(question['must_keep_separate']), '', '**연결한 근거:**', ''])
        for nid in question['evidence_node_ids']:
            n = nodes[nid]
            d = docs[n['document_id']]
            lines.append(f"- [{d['title']} · {n['locator']}]({d['source_url']}) · 시행 {d['effective_from']} · 확인 {d['checked_on']}\n  - 주소: `{nid}`")
        lines.extend(['', *['- ' + note for note in question['must_not_infer']], '',
                      '상태: `requires_project_context_and_review`. 아직 개별 과제의 최종 답변을 자동 판정하지 않는다.', ''])
    lines.extend(['## 데이터와 실행', '',
                  '- [공개 주소 카탈로그](../data/clause-catalog.json): 모든 조문 주소와 후보·질문에 쓰인 세부 주소, 원문 위치·판본·해시. 전체 원문 블록은 로컬 색인에 보관.',
                  '- [연결 후보·미매칭·미해결 참조](../data/clause-mappings.json)',
                  '- [초기 연결 표본과 질문](../data/clause-pilot.json)',
                  '- [담당자 검토 기록](../data/clause-mapping-reviews.json): 생성기가 이 파일을 덮어쓰지 않음.', '',
                  '```powershell', 'python tools/prepare_clause_mapping.py', 'python tools/prepare_clause_mapping.py --check',
                  'python tools/prepare_clause_mapping.py --lookup "urn:ra:rnd-costs-2026-05-06:art:25:para:4"', '```', '',
                  '처음 명령은 원문 수집·변환이 완료된 로컬 자료실을 사용한다. `--check`는 공개 파일만으로 검증한다. `--lookup`은 로컬 색인에서 원문과 문서 판본을 조회한다. 이 단계에서 외부 AI API 호출이나 자동 법률 판단은 수행하지 않는다.', ''])
    return '\n'.join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--lookup', help='로컬 조문 주소의 원문 조회')
    args = parser.parse_args()
    if args.lookup:
        index = json.loads(LOCAL.read_text(encoding='utf-8'))
        node = index['nodes'].get(args.lookup)
        if not node:
            raise SystemExit('해당 주소를 찾지 못했습니다.')
        doc = next(d for d in index['documents'] if d['id'] == node['document_id'])
        parent_article = node.get('article_node_id')
        if not parent_article and ':art:' in node['id']:
            parent_article = node['id'].split(':art:')[0] + ':art:' + node['id'].split(':art:')[1].split(':')[0]
        print(json.dumps({'document': doc, 'node': node, 'article_context': index['nodes'].get(parent_article)}, ensure_ascii=False, indent=2))
        return
    if args.check:
        catalog = json.loads(CATALOG.read_text(encoding='utf-8'))
        mappings = json.loads(MAPPINGS.read_text(encoding='utf-8'))
        validate(catalog, mappings)
        if REPORT.read_text(encoding='utf-8') != render(catalog, mappings):
            raise SystemExit('조문 매칭 문서를 다시 생성하세요.')
        print('Clause catalog, mappings and report validated.')
        return
    records = load_documents()
    index = make_index(records)
    direct, unresolved = direct_candidates(index, records)
    edges = direct + related_candidates(index)
    pilot = json.loads(PILOT.read_text(encoding='utf-8'))
    for seed in pilot['seeds']:
        source, target = resolve(index, seed['from']), resolve(index, seed['to'])
        edge = candidate(index, source['id'], target['id'], seed['relation'], [source['id'], target['id']], 'pilot_seed', note=seed['note'])
        edge['id'] += '-pilot'
        edges.append(edge)
    reviews = json.loads(REVIEWS.read_text(encoding='utf-8'))['reviews']
    orphans = apply_reviews(edges, reviews)
    questions = []
    for question in pilot['questions']:
        questions.append({**{k: v for k, v in question.items() if k != 'evidence'},
                          'evidence_node_ids': [resolve(index, selector)['id'] for selector in question['evidence']],
                          'answer_status': 'requires_project_context_and_review'})
    mapped = set()
    for edge in edges:
        node = index['nodes'][edge['from_id']]
        if node.get('article_id'):
            doc_root = node['id'].split(':art:')[0]
            mapped.add(doc_root + ':art:' + node['id'].split(':art:')[1].split(':')[0])
    mappings = {'schema_version': 1, 'baseline_document_id': next(d['id'] for d in index['documents'] if d['key'] == 'innovation-act'),
                'candidates': sorted(edges, key=lambda e: e['id']), 'unresolved_references': unresolved,
                'unmatched_articles': [n['id'] for n in index['nodes'].values() if n['kind'] == 'article' and n['document_key'] != 'innovation-act' and n['id'] not in mapped],
                'orphan_review_ids': orphans, 'questions': questions}
    catalog = make_catalog(index, mappings)
    validate(catalog, mappings)
    write(LOCAL, index, compact=True)
    write(CATALOG, catalog, compact=True)
    write(MAPPINGS, mappings)
    REPORT.write_text(render(catalog, mappings), encoding='utf-8')
    print(f"Prepared {len(index['nodes'])} addresses, {len(edges)} candidates, {len(mappings['unmatched_articles'])} unmatched articles.")


if __name__ == '__main__':
    main()
