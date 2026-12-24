"""Versioned clause addresses and conservative, reviewable mapping candidates."""
from collections import Counter
import hashlib
import math
import re
import unicodedata
from urllib.parse import quote

RELATIONS = {'direct_citation', 'delegation_or_mutatis_mutandis', 'content_related'}
BASE_TITLE = '국가연구개발혁신법'
REF = r'제\s*(\d+)\s*조(?:\s*의\s*(\d+))?(?:\s*제\s*(\d+)\s*항)?(?:\s*제\s*(\d+)\s*호)?'
MARKERS = '①②③④⑤⑥⑦⑧⑨⑩⑪⑫⑬⑭⑮⑯⑰⑱⑲⑳㉑㉒㉓㉔㉕㉖㉗㉘㉙㉚㉛㉜㉝㉞㉟㊱㊲㊳㊴㊵㊶㊷㊸㊹㊺㊻㊼㊽㊾㊿'
STOP = set('연구개발과제 연구개발기관 연구개발사업 중앙행정기관 과학기술정보통신부 전문기관 해당 경우 다음 사항 규정 기준 따른 따라 위하여 대하여 필요한 관한 또는 한다 있다 없다 있어 있는 대한 등의 이를 이다 하여 하거나 통하여 각호 각목 이하 포함 장관 기관 사람 정하는 정한 본문'.split())


def digest(value):
    return hashlib.sha256(value.encode('utf-8')).hexdigest()


def article_token(article_id):
    match = re.fullmatch(r'제(\d+)조(?:의(\d+))?', article_id)
    if not match:
        raise ValueError('조문 번호 확인 필요: ' + article_id)
    return match[1] + ('-' + match[2] if match[2] else '')


def document_uri(metadata):
    return 'urn:ra:' + quote(metadata['id'], safe='-')


def make_index(records):
    nodes, documents = {}, []

    def add(meta, node_id, kind, locator, text, parent=None, **extra):
        if node_id in nodes:
            raise ValueError('조문 주소 중복: ' + node_id)
        node = {'id': node_id, 'document_id': meta['id'], 'document_key': meta['key'],
                'kind': kind, 'locator': locator, 'parent_id': parent,
                'text': text, 'text_sha256': digest(text), **extra}
        nodes[node_id] = node
        return node

    for record in records:
        meta = record['metadata']
        doc = {k: meta[k] for k in ('id', 'key', 'title', 'source_url', 'effective_from', 'checked_on', 'source_sha256')}
        documents.append(doc)
        root = document_uri(meta)
        add(meta, root, 'document', meta['title'], meta['title'])
        structured = bool(meta.get('body_url')) or meta['key'] == 'innovation-act'
        for article in record['articles']:
            aid = root + ':art:' + article_token(article['id'])
            add(meta, aid, 'article', article['id'], '\n'.join(article['paragraphs']), root,
                article_id=article['id'], title=article['title'])
            paragraph, item, subitem = None, None, None
            for number, text in enumerate(article['paragraphs'], 1):
                uncertain = False
                probe = text
                if number == 1 and article['title']:
                    probe = re.sub(r'^' + re.escape(article['id']) + r'\([^)]*\)\s*', '', probe)
                hang = re.match('^([' + MARKERS + '])', probe) if structured else None
                ho = re.match(r'^(\d+(?:의\d+)?)\.\s', probe) if structured else None
                mok = re.match(r'^([가나다라마바사아자차카타파하])\.\s', probe) if structured else None
                if hang:
                    n = int(unicodedata.numeric(hang[1]))
                    pid = aid + ':para:' + str(n)
                    if pid not in nodes:
                        paragraph, item, subitem = pid, None, None
                        add(meta, pid, 'paragraph', f"{article['id']}제{n}항", text, aid,
                            article_id=article['id'], paragraph_number=n)
                    else:
                        paragraph, item, subitem = None, None, None
                        uncertain = True
                elif ho:
                    hid = (paragraph or aid) + ':item:' + ho[1].replace('의', '-')
                    if hid not in nodes:
                        item, subitem = hid, None
                        add(meta, hid, 'item', nodes[paragraph or aid]['locator'] + f'제{ho[1]}호', text,
                            paragraph or aid, article_id=article['id'])
                    else:
                        item, subitem = None, None
                        uncertain = True
                elif mok and item:
                    mid = item + ':subitem:' + quote(mok[1])
                    if mid not in nodes:
                        subitem = mid
                        add(meta, mid, 'subitem', nodes[item]['locator'] + mok[1] + '목', text, item,
                            article_id=article['id'])
                    else:
                        subitem = None
                        uncertain = True
                parent = subitem or item or paragraph or aid
                add(meta, aid + ':block:' + str(number), 'text_block',
                    article['id'] + f' · 본문 블록 {number}', text, parent,
                    article_id=article['id'], article_node_id=aid, source_line=number,
                    semantic_parent=parent if structured and not uncertain else None,
                    structure_uncertain=uncertain)
        for number, supplement in enumerate(record['supplements'], 1):
            if isinstance(supplement, str):
                # The original law converter retained supplement text as strings.
                text, heading = supplement, supplement[:90]
            else:
                heading = supplement['heading']
                text = '\n'.join([heading, *supplement['paragraphs']])
            add(meta, root + ':supplement:' + str(number), 'supplement', heading, text, root)
        for number, annex in enumerate(record.get('attachments', []), 1):
            match = re.match(r'^\[별표\s*(\d+)(?:의(\d+))?', annex['title'])
            form = re.match(r'^\[별지\s*제?(\d+)호', annex['title'])
            if match:
                token = 'table:' + match[1] + ('-' + match[2] if match[2] else '')
            elif form:
                token = 'form:' + form[1]
            else:
                token = 'entry:' + str(number)
            annex_id = root + ':annex:' + token
            rows = annex.get('paragraphs') or annex.get('pages') or []
            add(meta, annex_id, 'annex', annex['title'], '\n'.join(rows), root,
                asset_url=annex.get('pdf_url') or annex.get('hwp_url'), extraction_status=annex.get('status'))
            kind = 'page' if 'pages' in annex else 'text_block'
            for row_no, text in enumerate(rows, 1):
                add(meta, annex_id + (':page:' if kind == 'page' else ':block:') + str(row_no),
                    kind, annex['title'] + (f' · PDF {row_no}쪽' if kind == 'page' else f' · 텍스트 블록 {row_no}'),
                    text or '', annex_id, source_line=row_no)
    return {'schema_version': 1, 'documents': documents, 'nodes': nodes}


def resolve(index, selector):
    matches = [n for n in index['nodes'].values() if n['document_key'] == selector['document_key']]
    if 'kind' in selector:
        matches = [n for n in matches if n['kind'] == selector['kind']]
    if 'article_id' in selector:
        matches = [n for n in matches if n.get('article_id') == selector['article_id']]
    if 'paragraph_number' in selector:
        matches = [n for n in matches if n.get('paragraph_number') == selector['paragraph_number']]
    if 'contains' in selector:
        matches = [n for n in matches if selector['contains'] in n['text']]
    if 'annex_title_prefix' in selector:
        matches = [n for n in matches if n['locator'].startswith(selector['annex_title_prefix'])]
    if len(matches) != 1:
        raise ValueError(f'근거 선택은 유일해야 합니다 ({len(matches)}건): {selector}')
    return matches[0]


def candidate(index, source_id, target_id, relation, evidence_ids, method, flags=None, note=''):
    if relation not in RELATIONS or source_id == target_id:
        raise ValueError('연결 종류 또는 자기 연결 확인 필요')
    docs = {d['id']: d for d in index['documents']}
    fingerprint = digest('|'.join([source_id, target_id, relation]))
    hashes = [docs[index['nodes'][nid]['document_id']]['source_sha256'] + ':' + index['nodes'][nid]['text_sha256']
              for nid in [source_id, target_id, *evidence_ids]]
    return {'id': 'mapping-' + fingerprint[:24], 'from_id': source_id, 'to_id': target_id,
            'relation': relation, 'evidence_node_ids': evidence_ids, 'evidence_fingerprint': digest('|'.join(hashes)),
            'method': method, 'review_status': 'pending', 'flags': ['scope_and_version_not_confirmed', *(flags or [])],
            'note': note}


def law_aliases(record):
    definitions = {}
    text = '\n'.join(p for a in record['articles'] for p in a['paragraphs'])
    for title, alias in re.findall(r'「([^」]+)」\s*\(이하\s*["“]([^"”]+)["”]', text):
        definitions.setdefault(alias, set()).add(title)
    return [alias for alias, titles in definitions.items() if titles == {BASE_TITLE}]


def direct_candidates(index, records):
    baseline = next(d for d in index['documents'] if d['key'] == 'innovation-act')
    base = 'urn:ra:' + baseline['id']
    edges, unresolved = {}, []
    for record in records:
        key = record['metadata']['key']
        if key == 'innovation-act':
            continue
        patterns = [('full_document_name', re.compile(r'「?' + BASE_TITLE + r'」?\s*(?:\([^)]{0,100}\))?\s*' + REF))]
        for alias in law_aliases(record):
            patterns.append(('document_defined_alias', re.compile(r'(?<![가-힣A-Za-z])' + re.escape(alias) + r'\s*' + REF)))
        for node in index['nodes'].values():
            if node['document_key'] != key or node['kind'] != 'text_block' or 'article_node_id' not in node:
                continue
            for method, pattern in patterns:
                for match in pattern.finditer(node['text']):
                    if method == 'document_defined_alias' and re.search(r'(같은|해당|동일한|이)\s*$', node['text'][:match.start()]):
                        unresolved.append({'evidence_node_id': node['id'], 'reference': match[0],
                                           'reason': 'local_anaphora_requires_document_context'})
                        continue
                    art, sub, hang, ho = match.groups()
                    target = base + ':art:' + art + ('-' + sub if sub else '')
                    requested = match[0]
                    if target not in index['nodes']:
                        unresolved.append({'evidence_node_id': node['id'], 'reference': requested, 'reason': 'baseline_article_missing'})
                        continue
                    flags = []
                    if node.get('structure_uncertain'):
                        flags.append('source_structure_needs_review')
                    if hang:
                        child = target + ':para:' + hang
                        if child in index['nodes']:
                            target = child
                        else:
                            flags.append('requested_paragraph_missing')
                    if ho:
                        child = target + ':item:' + ho
                        if child in index['nodes']:
                            target = child
                        else:
                            flags.append('requested_item_missing')
                    if re.match(r'\s*부터', node['text'][match.end():]):
                        flags.append('reference_range_needs_review')
                    source = node.get('semantic_parent') or node['id']
                    if index['nodes'][source]['kind'] == 'article':
                        source = node['id']
                    edge = candidate(index, source, target, 'direct_citation', [node['id']], method, flags,
                                     '인용된 조항의 보관 기준 판본과의 연결 후보. 적용 판본과 인용 범위를 검토해야 함.')
                    # Distinct evidence is retained as separate provenance-bearing candidates.
                    edge['id'] += '-' + digest(node['id'])[:8]
                    edges[edge['id']] = edge
    return list(edges.values()), unresolved


def terms(text):
    words = re.findall(r'[가-힣]{2,}', text)
    normalized = [re.sub(r'(으로부터|에서는|으로|에서|에게|에는|부터|까지|이란|이라|이하|따른|한다|하며|하여|하고|되는|하는|되는|한다|은|는|이|가|을|를|의|에|와|과)$', '', word) for word in words]
    return Counter(word for word in normalized if len(word) >= 2 and word not in STOP)


def related_candidates(index, min_score=0.16):
    articles = [n for n in index['nodes'].values() if n['kind'] == 'article']
    targets = [n for n in articles if n['document_key'] == 'innovation-act']
    tokenized = {n['id']: terms(n.get('title', '') * 3 + ' ' + n['text']) for n in articles}
    frequency = Counter(term for counts in tokenized.values() for term in counts)
    def vector(counts):
        return {term: (1 + math.log(count)) * math.log(1 + len(articles) / frequency[term]) for term, count in counts.items()}
    vectors = {key: vector(counts) for key, counts in tokenized.items()}
    norms = {key: math.sqrt(sum(x*x for x in v.values())) for key, v in vectors.items()}
    edges = []
    for source in articles:
        if source['document_key'] == 'innovation-act':
            continue
        v = vectors[source['id']]
        ranked = []
        for target in targets:
            w = vectors[target['id']]
            shared = set(v) & set(w)
            if len(shared) < 2 or not norms[source['id']] or not norms[target['id']]:
                continue
            score = sum(v[t]*w[t] for t in sorted(shared)) / (norms[source['id']]*norms[target['id']])
            if score >= min_score:
                ranked.append((score, target, sorted(shared)))
        for score, target, shared in sorted(ranked, key=lambda item: (-item[0], item[1]['id']))[:2]:
            edge = candidate(index, source['id'], target['id'], 'content_related', [source['id']], 'lexical_overlap',
                             ['lexical_suggestion_not_semantic_or_legal_equivalence'], '내용상 관련 검토 후보. 단어 겹침만으로 연결을 확정하지 않음.')
            edge.update(lexical_score=round(score, 6), shared_terms=shared[:12])
            edges.append(edge)
    return edges


def apply_reviews(candidates, reviews):
    by_id = {review['candidate_id']: review for review in reviews}
    if len(by_id) != len(reviews):
        raise ValueError('검토 기록 ID 중복')
    for edge in candidates:
        review = by_id.get(edge['id'])
        if not review:
            continue
        if review['decision'] not in {'confirmed', 'rejected'} or not review.get('reviewer') or not review.get('note'):
            raise ValueError('검토자·결정·검토 메모가 필요합니다.')
        if review['evidence_fingerprint'] != edge['evidence_fingerprint']:
            edge['review_status'] = 'needs_recheck'
        else:
            edge['review_status'] = review['decision']
        edge['review'] = review
    return sorted(set(by_id) - {edge['id'] for edge in candidates})
