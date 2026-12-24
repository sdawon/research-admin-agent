"""Build the source-and-date guideline directory from collected official snapshots."""
import argparse
from copy import deepcopy
from datetime import date
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
SNAPSHOT = ROOT / 'data/guideline-map.json'
PAGE = ROOT / 'docs/guideline-map.md'
GROUP_COMMON = '공통 법령·기준'
GROUP_INSTITUTION = '수행기관 기준'


def compact(text):
    return re.sub(r'[\s·ㆍ「」]', '', text)


def find_references(document, targets):
    """Find full registered document names in body articles, excluding self/history."""
    found = {}
    # Match longer names first: mentioning the enforcement decree is not itself
    # evidence that the article separately cites the Act.
    ordered = sorted(targets, key=lambda item: len(compact(item['title'])), reverse=True)
    for article in document['articles']:
        text = compact('\n'.join(article['paragraphs']))
        for target in ordered:
            title = compact(target['title'])
            if title and title in text:
                if target['key'] != document['metadata']['key']:
                    locations = found.setdefault(target['key'], [])
                    if article['id'] not in locations:
                        locations.append(article['id'])
                text = text.replace(title, '')
    return [{'target_key': key, 'locations': places} for key, places in found.items()]


def partition(documents, ministries):
    names = ministries['ministries']
    if len(set(names)) != len(names):
        raise ValueError('부처 목록에 중복이 있습니다.')
    sections = {'common': [], 'ministries': [{'name': name, 'documents': []} for name in names],
                'institutions': []}
    buckets = {item['name']: item['documents'] for item in sections['ministries']}
    keys = set()
    for doc in documents:
        key = doc['key']
        if key in keys:
            raise ValueError('문서 키 중복: ' + key)
        keys.add(key)
        if doc['group'] == GROUP_COMMON:
            sections['common'].append(key)
        elif doc['group'] == GROUP_INSTITUTION:
            sections['institutions'].append(key)
        elif doc.get('ministry') in buckets:
            buckets[doc['ministry']].append(key)
        else:
            raise ValueError('부처 분류를 확인하세요: ' + key)
    return sections


def load_documents():
    law = json.loads((ROOT / 'data/normalized/law.json').read_text(encoding='utf-8'))
    law['metadata'].update(key='innovation-act', group=GROUP_COMMON, issuer='국가')
    records = [law]
    sources = json.loads((ROOT / 'data/guideline-sources.json').read_text(encoding='utf-8'))
    for source in sources:
        candidates = []
        for path in (ROOT / 'private/guideline-library').glob(source['key'] + '-*/document.json'):
            record = json.loads(path.read_text(encoding='utf-8'))
            if record['metadata']['source_url'] == source['source_url']:
                candidates.append(record)
        if len(candidates) != 1:
            raise ValueError(f"{source['key']}: 고정 출처와 일치하는 로컬 판본이 정확히 하나 필요합니다.")
        records.append(candidates[0])
    return records


def build_snapshot(records, ministries):
    fields = ('key', 'title', 'issuer', 'ministry', 'group', 'source_url',
              'effective_from', 'checked_on', 'id', 'version', 'source_sha256')
    documents = [{k: record['metadata'][k] for k in fields if k in record['metadata']} for record in records]
    for doc in documents:
        for field in ('effective_from', 'checked_on'):
            date.fromisoformat(doc[field])
    targets = [{**doc, 'collected': True} for doc in documents]
    collected_keys = {doc['key'] for doc in documents}
    for key, title in [('innovation-decree', '국가연구개발혁신법 시행령'),
                       ('innovation-rule', '국가연구개발혁신법 시행규칙')]:
        if key not in collected_keys:
            targets.append({'key': key, 'title': title, 'group': GROUP_COMMON, 'collected': False,
                            'source_url': 'https://www.law.go.kr/법령/' + title.replace(' ', '')})
    for record, doc in zip(records, documents):
        doc['citations'] = find_references(record, targets)
    return {'schema_version': 1, 'basis': deepcopy(ministries),
            'reference_method': '수집 판본의 본문 조항에서 등록 문서명 전체를 찾음. 부칙·별표와 약칭 단독은 제외. 인용은 적용·준용 또는 우선순위 확정이 아님.',
            'documents': documents, 'reference_targets': targets,
            'sections': partition(documents, ministries)}


def render(snapshot):
    docs = {d['key']: d for d in snapshot['documents']}
    targets = {d['key']: d for d in snapshot['reference_targets']}
    basis = snapshot['basis']
    sections = snapshot['sections']
    lines = ['# 공식 지침 구조도 · 출처와 기준일', '',
             '문서별 출처·시행일·원문 확인일을 붙인 자료 트리다. 공통 기준은 공통 영역에 한 번만 등록하고, 각 부처에서는 인용 표시로 연결한다.', '',
             '**날짜 구분:** 시행일은 확보한 판본의 시행일, 기준일은 원문 확인 기록일이다. 과제에 적용할 날짜·판본은 협약과 부칙 등으로 별도 확인한다.', '',
             f"**부처 분류 기준:** [{basis['source_article']}]({basis['source_url']}) · 시행 {basis['effective_from']} · 확인 {basis['checked_on']}. 아래 {len(basis['ministries'])}개 부는 각각 한 번씩 배치한다. 방위사업청 등은 발행기관으로 표시한다.", '',
             '**인용 표시:** 본문 조항에서 등록된 문서명 전체가 나온 위치를 표시한다. 인용했다는 사실만으로 그 문서의 전면 적용·준용을 확정하지 않는다. 인용 미검출은 관련 규정 없음과 다르며, 링크의 판본과 실제 적용 판본도 구분한다.', '',
             '```text', '공식 지침', '├─ 공통 적용 지침', f"├─ 부처별 사업 기준 · {len(sections['ministries'])}개 부", '│  └─ 부처 → 지침 → 출처 · 시행일 · 기준일 · 인용 문서', '└─ 수행기관 기준 → 서울대학교', '```', '']

    def item(key):
        d = docs[key]
        lines.extend([f"- **{d['title']}**", f"  - 유형: {d['group']} · 발행기관: {d['issuer']}",
                      f"  - 출처: [{d['issuer']} 공식 원문]({d['source_url']})",
                      f"  - 시행일: **{d['effective_from']}** · 기준일(원문 확인): **{d['checked_on']}**"])
        if not d['citations']:
            lines.append('  - 인용: 등록 문서명 기준 본문 인용 미검출. 다른 법령·약칭 인용 여부는 원문 확인.')
        for citation in d['citations']:
            t = targets[citation['target_key']]
            if t['group'] == GROUP_COMMON:
                kind = '공통 기준 인용'
            elif t.get('ministry') and t.get('ministry') != d.get('ministry'):
                kind = '타 부처 문서 인용'
            else:
                kind = '다른 문서 인용'
            title = t['title'] + ('' if t['collected'] else ' · 본문 미수집')
            places = ', '.join(citation['locations'])
            lines.append(f"  - {kind}: [{title}]({t['source_url']}) · [인용 위치: {places}]({d['source_url']})")
        lines.append('')

    lines.extend(['## 1. 공통 적용 지침', '', '적용 범위에 해당하는 과제의 공통 기준 후보다. 모든 재원·사업에 자동 적용한다는 뜻은 아니다.', ''])
    for key in sections['common']:
        item(key)
    lines.extend(['## 2. 부처별 사업 기준', '',
                  '부처 목록의 누락·중복 없이 현재 확보한 문서를 배치했다. 각 부처의 모든 사업 기준을 수집한 것은 아니다. **정책연구용역** 자료만 확보한 부처는 그 유형을 표시하며, 해당 부처의 R&D 기준 확보와 구분한다.', ''])
    for number, ministry in enumerate(sections['ministries'], 1):
        lines.extend(['<details>', f"<summary>{number:02d}. {ministry['name']} · {len(ministry['documents'])}건</summary>", ''])
        if ministry['documents']:
            for key in ministry['documents']:
                item(key)
        else:
            lines.extend(['- 해당 부처 문서 미수집. 관련 공고·협약에서 출처 확인 필요.', ''])
        lines.extend(['</details>', ''])
    lines.extend(['## 3. 수행기관 기준', '', '### 서울대학교', ''])
    for key in sections['institutions']:
        item(key)
    lines.extend(['## 4. 과제별로 추가할 자료', '',
                  '- 전문기관 세부 관리지침·사업 안내와 서식',
                  '- 사업공고·RFP, 서명된 협약·계약, 특약·별첨, 승인 변경본',
                  '- 해당 과제의 재원·참여 역할·기준일과 적용·준용 근거', '',
                  'IRIS·RCMS는 사용 시스템 정보로 별도 기록한다. 과제의 실제 적용 관계와 상위 규정 탐색은 확인한 근거에 따라 연결한다.', '',
                  '문서 트리와 인용 위치는 [구조화 데이터](../data/guideline-map.json)에 보관한다. 원문 수집 후 `python tools/build_guideline_map.py`로 재생성하고, `python tools/build_guideline_map.py --check`로 보관 데이터와 문서의 일치를 확인한다.', ''])
    return '\n'.join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='로컬 원문 없이 보관된 트리·문서의 일치 확인')
    args = parser.parse_args()
    if args.check:
        snapshot = json.loads(SNAPSHOT.read_text(encoding='utf-8'))
        if snapshot['sections'] != partition(snapshot['documents'], snapshot['basis']):
            raise SystemExit('부처 분류 데이터가 일치하지 않습니다.')
        if PAGE.read_text(encoding='utf-8') != render(snapshot):
            raise SystemExit('구조도 문서를 다시 생성하세요.')
        print('Directory data and document match.')
        return
    ministries = json.loads((ROOT / 'data/ministries.json').read_text(encoding='utf-8'))
    snapshot = build_snapshot(load_documents(), ministries)
    SNAPSHOT.write_text(json.dumps(snapshot, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    PAGE.write_text(render(snapshot), encoding='utf-8')
    print(f"Built {len(snapshot['documents'])} documents, {len(snapshot['sections']['ministries'])} ministries.")


if __name__ == '__main__':
    main()
