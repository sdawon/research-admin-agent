# 조문 주소와 혁신법 매칭 준비

수집 판본 29개 문서의 1,262개 조문과 항·호·목·별표·서식·원문 블록에 총 19,630개 주소를 부여했다.

## 주소 규칙

- `urn:ra:<문서판본ID>:art:13` — 제13조. 가지 조문은 `art:25-2`처럼 구분한다.
- `:para:4:item:1` — 원문 구조로 확인한 제4항제1호. 항 없는 조문의 호는 조문 바로 아래에 둔다.
- `:annex:table:2:page:1` — 별표 2의 PDF 1쪽. 별지서식은 `annex:form:1`이다.
- `:art:10:block:44` — 해당 보관 판본의 추출 텍스트 블록. 정식 제44항이라는 뜻이 아니다.
- 같은 판본·같은 추출 구조의 주소는 재생성해도 동일하다. 원문/본문 해시로 변경을 감지한다. 추출기의 블록 구분이 바뀌면 주소·근거를 재검토한다.
- HWP 표·목록은 항·호로 자동 확정하지 않는다. 부칙의 순번과 PDF 쪽수도 법적 조문 번호와 구분한다.

## 연결 후보와 검토 상태

| 종류 | 후보 수 | 의미 |
| --- | ---: | --- |
| 직접 인용 | 555 | 법령명 또는 문서에서 정의한 약칭 뒤의 조문 번호를 추출. 범위·약칭·대상 판본은 검토 필요 |
| 위임·준용 | 2 | 근거를 연결한 초기 검토 표본. 적용 조건 확인 필요 |
| 내용상 관련 | 264 | 단어 겹침 기반 추천 및 회의비 표본. 법적 동등성·우선순위 확정이 아님 |

검토 상태: {'pending': 821}. 후보가 없는 비기준 조문은 **미매칭 858개**로 남긴다. 미매칭은 규정 없음과 다르다.

자동 연결하지 못한 참조 16건, 현재 후보에서 찾지 못한 검토 기록 0건도 따로 보존한다. 범위 인용은 `reference_range_needs_review`로 표시하며 시작 조항 후보만 생성하는 경우가 있다.

자동 추출과 추천 결과는 모두 `pending`으로 시작한다. 검토자는 별도 검토 파일에 후보 ID, `confirmed` 또는 `rejected`, 검토자, 메모와 현재 근거 fingerprint를 기록한다. 재생성해도 검토를 보존하며 근거가 달라지면 `needs_recheck`로 돌린다. 검토자가 확인한 연결도 특정 과제에 적용을 확정한 것과는 별도다.

## 혁신법 제13조에서 시작하는 회의비 표본

| 출발 조항 | 대상 | 연결 종류 | 검토 |
| --- | --- | --- | --- |
| [서울대학교 산학협력연구 연구비 산정기준 · [별표 1] 연구비 청구 시 항목별 제출서류 목록 [개정 2022.5.1] [개정 2022.7.11] [개정 2023.3.1.] [개정 2024.6.11.] [개정 2024.11.1.] [개정 2025.6.17.] [개정 2025.10.20.] [개정 2026.7.7.] · 텍스트 블록 20](https://rimse.snu.ac.kr/community/data?bbsidx=7029&md=v) | [국가연구개발사업 연구개발비 사용 기준 · 제25조제5항](https://www.law.go.kr/LSW/admRulInfoP.do?admRulSeq=2100000278740) | 내용상 관련 후보 | pending |
| [국가연구개발사업 연구개발비 사용 기준 · 제25조제4항](https://www.law.go.kr/LSW/admRulInfoP.do?admRulSeq=2100000278740) | [국가연구개발혁신법 · 제13조제4항](https://www.law.go.kr/LSW/lsInfoR.do?lsiSeq=290757&efYd=20261002&ancYnChk=0&chrClsCd=010202) | 내용상 관련 후보 | pending |
| [국가연구개발사업 연구개발비 사용 기준 · 제25조의2제6항](https://www.law.go.kr/LSW/admRulInfoP.do?admRulSeq=2100000278740) | [국가연구개발혁신법 · 제13조제4항](https://www.law.go.kr/LSW/lsInfoR.do?lsiSeq=290757&efYd=20261002&ancYnChk=0&chrClsCd=010202) | 내용상 관련 후보 | pending |
| [국가연구개발사업 연구개발비 사용 기준 · 제1조](https://www.law.go.kr/LSW/admRulInfoP.do?admRulSeq=2100000278740) | [국가연구개발혁신법 · 제13조제4항](https://www.law.go.kr/LSW/lsInfoR.do?lsiSeq=290757&efYd=20261002&ancYnChk=0&chrClsCd=010202) | 위임·준용 후보 | pending |
| [국가연구개발사업 연구개발비 사용 기준 · 제25조제5항](https://www.law.go.kr/LSW/admRulInfoP.do?admRulSeq=2100000278740) | [국가연구개발혁신법 · 제13조제4항](https://www.law.go.kr/LSW/lsInfoR.do?lsiSeq=290757&efYd=20261002&ancYnChk=0&chrClsCd=010202) | 내용상 관련 후보 | pending |
| [서울대학교 민간연구비 관리 지침 · 제3조](https://rio.snu.ac.kr/board/archive?bbsidx=7302&md=v) | [서울대학교 연구비 관리 지침 · 서울대학교 연구비 관리 지침](https://www.law.go.kr/LSW/schlPubRulInfoP.do?schlPubRulSeq=2200000143779) | 위임·준용 후보 | pending |
| [서울대학교 산학협력연구 연구비 산정기준 · 제10조 · 본문 블록 44](https://rimse.snu.ac.kr/community/data?bbsidx=7029&md=v) | [국가연구개발사업 연구개발비 사용 기준 · 제25조제4항](https://www.law.go.kr/LSW/admRulInfoP.do?admRulSeq=2100000278740) | 내용상 관련 후보 | pending |

## 사용자 질문을 이용한 검증 준비

### 회의비 사전승인이 필요한가?

**추가로 확인할 정보:** 과제 유형·재원 / 확정한 적용 지침과 판본 / 집행일 / 회의 식비·회의장 임차료 등 지출 항목 / 연구활동비·연구혁신비 등 예산 비목 / 지원기관 별도 조건 / 기관 내부 사전 신청·결재 절차

**구분할 개념:** 사전 신청서 / 내부결재문서 또는 회의록 / 지원기관 사전승인 / 사후 증빙

**연결한 근거:**

- [국가연구개발사업 연구개발비 사용 기준 · 제25조제5항](https://www.law.go.kr/LSW/admRulInfoP.do?admRulSeq=2100000278740) · 시행 2026-05-06 · 확인 2026-12-25
  - 주소: `urn:ra:rnd-costs-2026-05-06:art:25:para:5`
- [서울대학교 산학협력연구 연구비 산정기준 · [별표 1] 연구비 청구 시 항목별 제출서류 목록 [개정 2022.5.1] [개정 2022.7.11] [개정 2023.3.1.] [개정 2024.6.11.] [개정 2024.11.1.] [개정 2025.6.17.] [개정 2025.10.20.] [개정 2026.7.7.] · 텍스트 블록 20](https://rimse.snu.ac.kr/community/data?bbsidx=7029&md=v) · 시행 2026-07-07 · 확인 2026-12-25
  - 주소: `urn:ra:snu-costs-2026-07-07:annex:table:1:block:20`
- [서울대학교 산학협력연구 연구비 산정기준 · 제2조](https://rimse.snu.ac.kr/community/data?bbsidx=7029&md=v) · 시행 2026-07-07 · 확인 2026-12-25
  - 주소: `urn:ra:snu-costs-2026-07-07:art:2`

- 공통 기준에서 사전이라는 단어를 못 찾았다고 사전승인 불필요로 답하지 않음
- 서울대 식비 제출서류를 모든 기관·모든 회의비 항목에 적용하지 않음

상태: `requires_project_context_and_review`. 아직 개별 과제의 최종 답변을 자동 판정하지 않는다.

### 회의비 지출 시 과제 미참여자가 있으면 되는가, 아니면 외부기관 참여자여야 하는가?

**추가로 확인할 정보:** 확정한 적용 지침과 판본 / 집행일 / 지출 항목이 식비인지 / 예산 비목과 연구혁신비 적용 가능 여부 / 참석자별 해당 과제 참여 여부 / 참석자별 소속기관 / 지원기관·수행기관 별도 조건

**구분할 개념:** 해당 과제 참여 여부 / 수행기관과 동일 기관 소속 여부 / 연구활동비 / 연구혁신비 / 회의 식비 / 다른 회의 개최 비용

**연결한 근거:**

- [국가연구개발사업 연구개발비 사용 기준 · 제25조제4항](https://www.law.go.kr/LSW/admRulInfoP.do?admRulSeq=2100000278740) · 시행 2026-05-06 · 확인 2026-12-25
  - 주소: `urn:ra:rnd-costs-2026-05-06:art:25:para:4`
- [국가연구개발사업 연구개발비 사용 기준 · 제25조의2제6항](https://www.law.go.kr/LSW/admRulInfoP.do?admRulSeq=2100000278740) · 시행 2026-05-06 · 확인 2026-12-25
  - 주소: `urn:ra:rnd-costs-2026-05-06:art:25-2:para:6`
- [국가연구개발사업 연구개발비 사용 기준 · 부 칙 <제2026-38호, 2026. 5. 6.>](https://www.law.go.kr/LSW/admRulInfoP.do?admRulSeq=2100000278740) · 시행 2026-05-06 · 확인 2026-12-25
  - 주소: `urn:ra:rnd-costs-2026-05-06:supplement:11`
- [서울대학교 산학협력연구 연구비 산정기준 · 제10조 · 본문 블록 44](https://rimse.snu.ac.kr/community/data?bbsidx=7029&md=v) · 시행 2026-07-07 · 확인 2026-12-25
  - 주소: `urn:ra:snu-costs-2026-07-07:art:10:block:44`

- 외부기관 소속자를 과제 미참여자로 자동 판단하지 않음
- 동일 기관 소속자를 과제 참여자로 자동 판단하지 않음
- 한 참석자 조건 충족만으로 지출 전체를 적정하다고 확정하지 않음
- 연구혁신비 조항을 연구활동비 식비에 적용하지 않음

상태: `requires_project_context_and_review`. 아직 개별 과제의 최종 답변을 자동 판정하지 않는다.

## 데이터와 실행

- [공개 주소 카탈로그](../data/clause-catalog.json): 모든 조문 주소와 후보·질문에 쓰인 세부 주소, 원문 위치·판본·해시. 전체 원문 블록은 로컬 색인에 보관.
- [연결 후보·미매칭·미해결 참조](../data/clause-mappings.json)
- [초기 연결 표본과 질문](../data/clause-pilot.json)
- [담당자 검토 기록](../data/clause-mapping-reviews.json): 생성기가 이 파일을 덮어쓰지 않음.

```powershell
python tools/prepare_clause_mapping.py
python tools/prepare_clause_mapping.py --check
python tools/prepare_clause_mapping.py --lookup "urn:ra:rnd-costs-2026-05-06:art:25:para:4"
```

처음 명령은 원문 수집·변환이 완료된 로컬 자료실을 사용한다. `--check`는 공개 파일만으로 검증한다. `--lookup`은 로컬 색인에서 원문과 문서 판본을 조회한다. 이 단계에서 외부 AI API 호출이나 자동 법률 판단은 수행하지 않는다.
