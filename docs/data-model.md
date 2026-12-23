# 데이터 설계

## 지침 판본 (`data/guidelines.json`)

각 항목은 수정 가능한 문서명이 아니라 특정 판본을 가리킵니다. 개정 시 새 ID로 추가합니다. 아래는 데이터 구조 설명용 값이며 실제 기관 규정이 아닙니다.

```json
{
  "id": "unique-version-id",
  "title": "문서명",
  "version": "개정번호 또는 판본",
  "issuer": "발행기관",
  "effective_from": "2026-01-01",
  "effective_to": null,
  "source_url": "https://example.org/official-document",
  "scope": {
    "ministry": [],
    "agency": ["적용 전문기관"],
    "institution": [],
    "program": []
  },
  "review_status": "draft",
  "notes": "적용 범위, 경과조치, 검토 메모"
}
```

`review_status`는 `draft` 또는 `verified`입니다. `verified`는 출처와 범위를 사람이 대조했다는 뜻입니다. 법률 검토 완료를 보장하지 않습니다. 배열 내 값은 OR, 서로 다른 범위 항목은 AND로 적용합니다. 비어 있는 배열에는 범위 제한이 없습니다. 실제 문서가 폐지되거나 대체된 경우 적용 종료일을 확인해야 합니다.

## 비교 기록 (`data/comparisons.json`)

```json
{
  "id": "unique-comparison-id",
  "baseline_id": "innovation-act-20261002",
  "guideline_id": "unique-version-id",
  "article_id": "제13조",
  "locator": "기관 지침 조항 또는 페이지",
  "quote": "실제 기관 지침 원문",
  "kind": "예외 후보",
  "difference": "법률 기준과의 차이 및 적용 조건",
  "authority": "예외 허용·위임 근거 또는 확인할 사항",
  "review_status": "draft"
}
```

차이 유형은 `예외 후보`, `추가 절차`, `구체화`, `충돌 검토 필요`입니다. 기관의 문서 위치와 원문을 반드시 함께 기록합니다. `baseline_id`와 `guideline_id`는 각각 비교 당시 판본을 고정합니다. 여러 법률 판본의 동시 비교는 아직 지원하지 않습니다.

## 과제와 지정 기록

과제는 브라우저에 저장하며 공개 데이터와 분리합니다. 입력 정보는 과제명, 적용 기준일, 소관 부처, 전문기관, 수행기관, 사업명입니다. 지정 기록에는 지침 ID·문서명·판본·시행일·출처·지정 사유·지정 시각·지정 당시 추천 판정을 보관합니다.

후보는 법적 적용 판단이 아닙니다. 부칙의 적용례·경과조치, 협약상 적용 판본, 특수 사업의 적용 제외 등은 사람이 검토하고 지정 사유에 남깁니다.
