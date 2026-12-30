# PULSE

> No guess. Just evidence.

매출의 맥을 짚고, 근거가 있을 때만 이유를 말하는 커머스 진단 서비스의 시제품이다.

대부분의 분석 도구는 "매출이 줄었습니다" 뒤에 그럴듯한 이유를 붙인다. PULSE는 판매, 배송, 반품, 리뷰 기록을 맞춰 보고 **같은 시기에 함께 변한 것이 있을 때만** 원인을 말한다. 없으면 모른다고 적고, 무엇을 확인했는지 남긴다. 그리고 정답을 아는 가상 쇼핑몰로 스스로를 채점한다.

모든 고객, 상품, 주문, 리뷰는 **가상 데이터**다. 쇼핑몰 "모퉁이상점"도 가상이며 패션의류, 홈리빙, 뷰티, 여름가전, 디지털액세서리를 판다.

## 실행

```bash
pip install pandas numpy scipy scikit-learn anthropic
python generate_data.py          # 데이터 생성 (약 10초)
python validate_data.py          # 데이터 검증
python evaluate.py               # 진단과 채점 (약 20초)
python evaluate.py --seeds 10    # 새 쇼핑몰 20곳으로 반복 시험 (약 6분)
python build_page.py             # output/index.html 생성. 앞의 두 evaluate 결과가 필요하다
```

## 구조

| 위치 | 역할 |
|---|---|
| `datagen/` | 데이터 생성. `config.py` 규모, `scenarios.py` 심을 상황, `schema.py` 표 정의, `phrases.py` 리뷰 문구 |
| `engine/` | 진단. `clean.py` 정리 → `classify.py` 리뷰 분류 → `diagnose.py` 탐지와 원인 확인 |
| `evaluate.py` | 진단 결과를 정답과 비교 |
| `web/template.html`, `build_page.py` | 결과 화면 |
| `data/raw` | 오류가 섞인 CSV. 진단 엔진의 입력 |
| `data/clean` | 오류를 넣기 전의 CSV |
| `data/ground_truth` | 심은 상황, 넣은 오류, 리뷰 라벨 |

`engine/diagnose.py`는 심은 상황과 넣은 오류를 읽지 않는다. 리뷰 라벨은 `classify.py`의 학습에만 쓰며, 각 리뷰는 그 문구를 본 적 없는 모델이 분류한다.

## 데이터

기간은 2024-12-01부터 2026-11-30까지 24개월이다. 여름이 두 번 있어야 계절성과 성장을 구분할 수 있다.

| 파일 | clean 행 수 | 주요 컬럼 |
|---|---:|---|
| customers | 6,000 | 성별, 연령대, 가입일, 지역, `acquisition_channel`(최초 유입 경로) |
| products | 100 | 상품명, 카테고리, 브랜드, 현재 가격, 원가, 출시일, 판매 상태 |
| orders | 24,000 | 주문일, 상태, 결제 수단, 배송 지역, 출고일, 배송 완료일, 배송비, 총액 |
| order_items | 39,594 | 수량, 구매 당시 단가, `discount`(그 줄 전체의 할인액) |
| website_sessions | 600,000 | 방문일, 기기, 이번 방문의 유입 경로, 퍼널 4단계, `order_id`(구매한 방문만) |
| reviews | 8,000 | 작성일, 별점, 내용 |

전체 컬럼과 PostgreSQL 타입은 `datagen/schema.py`에 있다. 첫 컬럼이 기본 키다.

```text
customers ─┬─< orders ─┬─< order_items >── products
           │           ├─< reviews >────── products
           │           └── website_sessions (구매한 방문과 1:1)
           ├─< reviews
           └─< website_sessions (비회원은 빈 값)
```

- `total_amount = Σ(quantity × unit_price − discount) + shipping_fee`
- 리뷰는 배송이 끝난 구매 상품에만 하나씩 달린다.
- `sentiment_label`은 별점을 보지 않고 글 내용으로만 정했다. 별점과 어긋나는 리뷰가 일부러 섞여 있다.
- `eval_fold`가 같은 리뷰끼리만 문구를 공유한다. 모델을 평가할 때는 이 값으로 학습용과 평가용을 나눠야 한다.

## 심은 상황

전체 정의는 `data/ground_truth/business_scenarios.json`에 있다. `observed`는 데이터에서 확인되는 사실, `hypothesis`는 만들 때 정한 원인이다.

| ID | 내용 |
|---|---|
| S01 | 저소음 키보드 판매 비중이 2026년 6월부터 절반 |
| S02 | 여름가전이 6~8월에 집중, 두 해 반복 |
| S03, S04 | 할인 행사 2회 |
| S05, S06 | 뷰티 성장, 홈리빙 하락 |
| S07 | 조립식 5단 선반의 출고 지연과 배송 불만 (2026년 8~9월) |
| S08 | 7in1 USB 허브의 품질 불만과 반품 증가 (2026년 3~5월) |
| S09 | 설 연휴 전체 배송 지연과 부정 리뷰 급증 |
| S10 | 슬림 스트레이트 슬랙스의 반복되는 사이즈 불만 |
| S11~S15 | 별점 높은 불만 리뷰, 채널별 전환율, 단골 집중, 첫 구매와 재구매, 장기 미구매 |
| C01, C02 | 문제가 없는 대조군. C02는 가을에 판매가 줄지만 계절 탓이다 |

## 시험 결과

기준값을 조정할 때 쓰지 않은 시드 2001~2010으로 쇼핑몰을 새로 만들어 시험했다.

| 항목 | 결과 |
|---|---|
| 심은 상황을 찾은 비율 | 148/150 |
| 잘못 알린 문제 (상황을 심은 10곳) | 4건, 그중 1건은 대조군 상품 |
| 잘못 알린 문제 (상황이 없는 10곳) | 3건 |

## 한계

- 데이터와 진단 규칙을 같은 쪽에서 만들었다. 실제 쇼핑몰에서는 성능이 이보다 낮을 것이다.
- 리뷰는 정해진 문구를 조합한 것이라 실제보다 단조롭다. 주제 분류에 쓰는 낱말 목록도 같은 사람이 만들었으므로 분류 점수는 높게 나온 값으로 봐야 한다.
- 별점 높은 리뷰 속 불만의 비율(S11)을 매번 실제보다 높게 계산한다.
- "원인 찾음"은 같은 시기에 함께 변한 기록이 있다는 뜻이며 인과관계의 증명이 아니다.
- 아직 LLM은 쓰지 않는다. 문장은 규칙으로 만든다. 리뷰 분류를 LLM으로 바꾸려면 `engine/classify.py`의 `predict()`를 교체하면 된다.
