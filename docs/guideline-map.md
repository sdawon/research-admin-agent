# 공식 원문 기반 연구행정 지침 구조도

작성·원문 확인: 2026-12-25. 이 프로젝트에서 정리한 탐색 지도다. 분류도는 수집 범위를, 참조도는 원문에서 확인한 문서 간 연결을 나타낸다. 모든 과제에 공통으로 적용되는 우선순위를 정한 그림은 아니다.

## 1. 전체 자료 분류

혁신법 1건과 [출처 목록](../data/guideline-sources.json)의 26건을 합쳐 27건이다. 선은 자료의 분류·구성을 나타낸다.

```mermaid
flowchart TB
    ROOT["연구행정 공식 자료 · 27건"]
    ROOT --- COMMON["공통 법령·기준 · 2건"]
    ROOT --- BUSINESS["부처·청 사업 기준 · 15건"]
    ROOT --- POLICY["정책연구용역 기준 · 7건"]
    ROOT --- SNU["서울대 수행기관 기준 · 3건"]
    COMMON --- ACT["국가연구개발혁신법"]
    COMMON --- COST["국가연구개발사업 연구개발비 사용 기준"]
    BUSINESS --- BM["과기정통부 · 산업통상부 · 국방부 등<br/>사업·사업군별 규정"]
    POLICY --- PM["재정경제부 · 교육부 · 외교부 등<br/>정책연구용역 관리 규정"]
    SNU --- S1["연구비 관리 지침"]
    SNU --- S2["민간연구비 관리 지침"]
    SNU --- S3["산학협력연구 연구비 산정기준"]
    ROOT -. "과제마다 확보·연결" .-> TASK["개별 과제 문서<br/>공고 · 협약 · 계약 · 특약 · 승인 변경본"]
    ROOT -. "별도 수집 대상" .-> NEXT["시행령·시행규칙<br/>전문기관 세부 지침 · 기타 수행기관 규정"]
```

부처 기준은 출처 목록에 있는 문서의 분류다. 정책연구용역 기준만 확보한 부처에 대해 R&D 기준까지 확보했다는 뜻은 아니다. 시행령·시행규칙은 별도 판본 자료실에 아직 수록하지 않았다.

## 2. 조항에서 확인한 문서 연결

화살표 방향은 **참조하는 문서 → 참조 대상**, 단 ‘고시 근거’는 법률 → 고시다. 문서명 간 연결을 표시하며, 참조 대상의 적용 판본은 과제 기준일·협약·부칙에 따라 별도로 확인한다. 조항 연결을 확인한 사실과 특정 과제에 적용을 확정한 사실을 구분한다.

```mermaid
flowchart LR
    ACT["국가연구개발혁신법"]
    COST["연구개발비 사용 기준"]
    ENV["환경기술개발사업 운영규정"]
    SNU["서울대 연구비 관리 지침"]
    PRIVATE["서울대 민간연구비 관리 지침"]
    CALC["서울대 연구비 산정기준"]
    ACT -->|"제13조제4항 · 고시 근거"| COST
    ENV -->|"제31조 · 사용 기준 참조"| COST
    SNU -->|"제2조제1항 · 정부 지원 국가R&D"| ACT
    PRIVATE -->|"제3조 · 미규정 일반 관리사항 준용"| SNU
    CALC -->|"제1조 · 위임 문서로 명시"| SNU
```

| 연결 | 근거와 확인 범위 | 공식 출처 |
| --- | --- | --- |
| 혁신법 → 연구개발비 사용 기준 | 제13조제4항에서 과학기술정보통신부장관이 고시하는 사용 기준에 따른 계상·사용을 규정 | [혁신법 해당 판본](https://www.law.go.kr/LSW/lsInfoR.do?lsiSeq=290757&efYd=20261002&ancYnChk=0&chrClsCd=010202), [사용 기준 해당 판본](https://www.law.go.kr/LSW/admRulInfoP.do?admRulSeq=2100000278740) |
| 환경기술개발사업 운영규정 → 사용 기준 | 제31조에서 해당 사용 기준을 참조 | [운영규정 해당 판본](https://www.law.go.kr/LSW/admRulInfoP.do?admRulSeq=2100000273764) |
| 서울대 연구비 관리 지침 → 혁신법 | 제2조제1항의 정부 지원 국가연구개발사업에 관한 연결. 지원기관 규정·지침도 함께 언급하며, 제2항은 지원기관 별도 기준이 있는 경우를 구분 | [서울대 지침 해당 판본](https://www.law.go.kr/LSW/schlPubRulInfoP.do?schlPubRulSeq=2200000143779) |
| 서울대 민간연구비 지침 → 서울대 연구비 관리 지침 | 제3조에서 별도로 정하지 않은 연구과제·연구비의 일반 관리사항에 한해 준용. 제2조의 적용 범위와 지원기관 별도 기준도 확인 | [공식 게시물·HWP](https://rio.snu.ac.kr/board/archive?bbsidx=7302&md=v) |
| 서울대 연구비 산정기준 → 서울대 연구비 관리 지침 | 제1조에서 서울대 연구비 관리 규정 및 지침의 위임 사항과 세부 기준을 목적으로 명시. 실제 항목 적용은 제2조 등 별도 확인 | [공식 게시물·HWP](https://rimse.snu.ac.kr/community/data?bbsidx=7029&md=v) |

## 3. 내 과제와 연결하는 흐름

아래 점선은 앞으로 담당자가 근거를 확인해 연결할 작업 흐름이다. 특정 과제의 적용 결과가 아니다.

```mermaid
flowchart LR
    P["내 과제"] -.-> ID["재원 · 원사업 · 참여 역할<br/>협약·계약 유형 · 검토 기준일"]
    ID -.-> DOC["공고 · 서명된 협약·계약<br/>별첨 · 특약 · 승인 변경본"]
    DOC -. "적용·준용 근거 확인" .-> RULE["공통 기준 + 해당 사업 기준<br/>+ 수행기관 기준 중 관련 문서"]
    RULE -. "판본·적용례·경과조치 확인" .-> RESULT["문서·조항별<br/>적용 / 적용 제외 / 추가 확인 필요"]
    RESULT -.-> WORK["회의비 등 업무의 규정 · 증빙 · 서식"]
```

IRIS·RCMS 이용 정보는 과제관리·연구비관리 시스템 속성으로 기록한다. 규정 구조도의 상하위 노드로 두지 않는다. 해당 업무에 별도 규정이 없다고 확인된 경우에는 위 표처럼 근거가 확인된 연결을 따라 관련 규정을 찾는다. 연결되지 않은 문서를 자동으로 상위 규정으로 간주하지 않는다.

## 4. 수집 문서 찾아보기

아래 목록의 문서명은 공식 출처로 연결된다. 판본·시행일과 원문은 자료실에서 확인한다.

<!-- catalog:start -->

### 공통 법령·기준

- [국가연구개발혁신법](https://www.law.go.kr/LSW/lsInfoP.do?lsiSeq=290757&efYd=20261002)
- [국가연구개발사업 연구개발비 사용 기준](https://www.law.go.kr/LSW/admRulInfoP.do?admRulSeq=2100000278740) · 과학기술정보통신부

### 부처·청 사업 기준

- [산업기술혁신사업 공통 운영요령](https://www.law.go.kr/LSW/admRulInfoP.do?admRulSeq=2100000289218) · 산업통상부
- [환경기술개발사업 운영규정](https://www.law.go.kr/LSW/admRulInfoP.do?admRulSeq=2100000273764) · 기후에너지환경부
- [국방과학기술혁신 촉진법](https://www.law.go.kr/LSW/lsInfoP.do?lsiSeq=283941&efYd=20260911) · 국가
- [방위사업관리규정](https://www.law.go.kr/LSW/admRulInfoP.do?admRulSeq=2100000289536) · 방위사업청
- [국방연구개발사업 출연금의 지급·사용 및 관리에 관한 고시](https://www.law.go.kr/LSW/admRulInfoP.do?admRulSeq=2100000206396) · 방위사업청
- [과학기술정보통신부 과학기술분야 연구개발사업처리규정](https://www.law.go.kr/LSW/admRulInfoP.do?admRulSeq=2100000285280) · 과학기술정보통신부
- [정보통신·방송 연구개발 관리규정](https://www.law.go.kr/LSW/admRulInfoP.do?admRulSeq=2100000258836) · 과학기술정보통신부
- [문화체육관광 연구개발사업관리규정](https://www.law.go.kr/LSW/admRulInfoP.do?admRulSeq=2100000246084) · 문화체육관광부
- [농림축산식품 연구개발사업 운영규정](https://www.law.go.kr/LSW/admRulInfoP.do?admRulSeq=2100000276618) · 농림축산식품부
- [보건의료기술 연구개발사업 운영·관리규정](https://www.law.go.kr/LSW/admRulInfoP.do?admRulSeq=2100000233560) · 보건복지부
- [국토교통부소관 연구개발사업 운영규정](https://www.law.go.kr/LSW/admRulInfoP.do?admRulSeq=2100000282288) · 국토교통부
- [해양수산 연구개발사업 운영규정](https://www.law.go.kr/LSW/admRulInfoP.do?admRulSeq=2100000265052) · 해양수산부
- [중소기업기술개발 지원사업 운영요령](https://www.law.go.kr/LSW/admRulInfoP.do?admRulSeq=2100000273462) · 중소벤처기업부
- [행정안전부 소관 재난안전분야 연구개발사업 처리규정](https://www.law.go.kr/LSW/admRulInfoP.do?admRulSeq=2100000269368) · 행정안전부
- [산업안전보건 연구개발사업 관리 등에 관한 규정](https://www.law.go.kr/LSW/admRulInfoP.do?admRulSeq=2100000275766) · 고용노동부

### 부처 정책연구용역 기준

- [재정경제부 정책연구 관리 규정](https://www.law.go.kr/LSW/admRulInfoP.do?admRulSeq=2100000272604) · 재정경제부
- [교육부 정책연구용역 관리규정](https://www.law.go.kr/LSW/admRulInfoP.do?admRulSeq=2100000237422) · 교육부
- [외교부 정책연구용역 관리규정](https://www.law.go.kr/LSW/admRulInfoP.do?admRulSeq=2100000250884) · 외교부
- [통일부 정책연구용역 관리규정](https://www.law.go.kr/LSW/admRulInfoP.do?admRulSeq=2100000189926) · 통일부
- [법무부 정책연구 관리 규정](https://www.law.go.kr/LSW/admRulInfoP.do?admRulSeq=2100000237304) · 법무부
- [국가보훈부 정책연구용역 관리규정](https://www.law.go.kr/LSW/admRulInfoP.do?admRulSeq=2100000247728) · 국가보훈부
- [성평등가족부 정책연구 관리규정](https://www.law.go.kr/LSW/admRulInfoP.do?admRulSeq=2100000265528) · 성평등가족부

### 수행기관 기준

- [서울대학교 연구비 관리 지침](https://www.law.go.kr/LSW/schlPubRulInfoP.do?schlPubRulSeq=2200000143779) · 서울대학교
- [서울대학교 민간연구비 관리 지침](https://rio.snu.ac.kr/board/archive?bbsidx=7302&md=v) · 서울대학교
- [서울대학교 산학협력연구 연구비 산정기준](https://rimse.snu.ac.kr/community/data?bbsidx=7029&md=v) · 서울대학교

<!-- catalog:end -->
