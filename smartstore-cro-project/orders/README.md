# orders/ — 주문별 작업 폴더 (내용은 업로드되지 않음)

주문이 들어오면 아래 구조로 폴더를 만듭니다. 폴더 이름 = `연도-월-순번`.

```
orders/
└── 2026-12-001/
    ├── input/
    │   ├── 01.png, 02.png ...   ← 고객이 보낸 상세페이지 캡처 (위→아래 순서대로 번호)
    │   ├── stats.txt            ← 스마트스토어센터 통계 (유입수, 결제전환율 등)
    │   └── brief.txt            ← 고객 자료요청서 답변 (상품명, 타깃, 강점, 가격 등)
    └── output/
        ├── report.md            ← 진단 리포트 (detail-page-audit 결과)
        ├── copy.md              ← 상세페이지 원고 (detail-page-rewrite 결과)
        └── review_log.md        ← 본인 검수 기록 (금지표현 검수표 체크)
```

`.gitignore` 설정으로 이 폴더의 주문 자료는 GitHub에 올라가지 않습니다.
