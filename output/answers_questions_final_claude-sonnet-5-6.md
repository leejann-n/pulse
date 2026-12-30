# 질문별 LLM 실행 결과

`python evaluate_answers.py --llm`이 만든 파일. 모델 `claude-sonnet-5-6`, 질문 파일 `questions_final.csv`, 질문마다 3번 실행했다.

- linked: 회차별 3 / 3 / 3, 3번 모두 통과 3 (문항 3)
- unknown: 회차별 7 / 7 / 7, 3번 모두 통과 7 (문항 7)
- none: 회차별 5 / 5 / 5, 3번 모두 통과 5 (문항 5)
- 전체: 회차별 15 / 15 / 15, 3번 모두 통과 15 (문항 15)
- 통과한 실행 45/45번, none 질문에 진단을 내놓은 실행 0번, 되물은 실행 0번
- 3번의 결과가 서로 달랐던 질문: 없음
- 질문 하나당 평균 1.9초 (가장 오래 3.3초)
- 낱말 방식으로 돌아간 실행 0번
- 호출 45번, 입력 토큰 215010, 출력 토큰 7138

| # | 질문 | 1회 | 2회 | 3회 | 틀린 이유 |
|---|---|---|---|---|---|
| 1 | 허브 요새도 불량 많아? | 없음 O | 없음 O | 없음 O |  |
| 2 | 택배 늦는게 택배사 탓이야 우리 탓이야 | K02 O | K02 O | K02 O |  |
| 3 | 화장품 요즘 잘 나가? | K10 O | K10 O | K10 O |  |
| 4 | 작년 11월에 주문 왜 튀었어 | K08 O | K08 O | K08 O |  |
| 5 | 여름에 뭐가 제일 잘 팔려 | K07 O | K07 O | K07 O |  |
| 6 | 슬렉스 후기 왜 안좋음 | K01 O | K01 O | K01 O |  |
| 7 | 단골이 주문에서 차지하는 비중 어느정도야 | K12 O | K12 O | K12 O |  |
| 8 | 별점은 높은데 욕하는 후기도 있나 | K13 O | K13 O | K13 O |  |
| 9 | 처음 산 사람이랑 또 산 사람이랑 쓰는 돈 달라? | K14 O | K14 O | K14 O |  |
| 10 | 어디서 들어온 손님이 제일 잘 사? | K11 O | K11 O | K11 O |  |
| 11 | 올해 2월에 후기 왜이리 험악했어 | K02 O | K02 O | K02 O |  |
| 12 | 재고 얼마나 남았어? | 없음 O | 없음 O | 없음 O |  |
| 13 | 포장 터져서 온거 신고 몇건이야 | 없음 O | 없음 O | 없음 O |  |
| 14 | 선풍기 시끄럽다는 말 있어? | 없음 O | 없음 O | 없음 O |  |
| 15 | 이불 추천해줘 | 없음 O | 없음 O | 없음 O |  |

## 1. 허브 요새도 불량 많아?

**1회** 진단: 없음 / 통과

- 질문 이해: `{"types":["quality_issue"],"products":["P0091"],"categories":[],"topics":["상품 품질"],"period":{"event":null,"year":null,"month":null,"season":null,"recent":true,"other":null},"status":"ok","broad":false}`

그 시기에는 뚜렷한 문제를 찾지 못했습니다.  
찾아본 것: 7in1 USB 허브의 상품 품질 불만  
가장 가까운 진단: 7in1 USB 허브에 상품 품질 불만이 몰렸습니다 (2026-03-01 ~ 2026-06-06)

**2회** 진단: 없음 / 통과

- 질문 이해: `{"types":["quality_issue"],"products":["P0091"],"categories":[],"topics":["상품 품질"],"period":{"event":null,"year":null,"month":null,"season":null,"recent":true,"other":null},"status":"ok","broad":false}`

그 시기에는 뚜렷한 문제를 찾지 못했습니다.  
찾아본 것: 7in1 USB 허브의 상품 품질 불만  
가장 가까운 진단: 7in1 USB 허브에 상품 품질 불만이 몰렸습니다 (2026-03-01 ~ 2026-06-06)

**3회** 진단: 없음 / 통과

- 질문 이해: `{"types":["quality_issue"],"products":["P0091"],"categories":[],"topics":["상품 품질"],"period":{"event":null,"year":null,"month":null,"season":null,"recent":true,"other":null},"status":"ok","broad":false}`

그 시기에는 뚜렷한 문제를 찾지 못했습니다.  
찾아본 것: 7in1 USB 허브의 상품 품질 불만  
가장 가까운 진단: 7in1 USB 허브에 상품 품질 불만이 몰렸습니다 (2026-03-01 ~ 2026-06-06)


## 2. 택배 늦는게 택배사 탓이야 우리 탓이야

**1회** 진단: K02 / 통과

- 질문 이해: `{"types":["negative_review_spike"],"products":[],"categories":[],"topics":["배송"],"period":{"event":null,"year":null,"month":null,"season":null,"recent":false,"other":null},"status":"ok","broad":false}`

요약  
[K02] 쇼핑몰 전체의 배송 부정 리뷰 비율이 평소 3.4%에서 이 기간 13.6%로 늘었습니다. 같은 시기에 함께 변한 것은 주문부터 출고까지 0.9일 → 1.5일입니다 (증명된 원인은 아닙니다). 해당 기간 출고 물량과 택배사별 소요일을 확인하고, 다음 연휴에는 도착 예정일을 미리 늘려 안내하세요.

**2회** 진단: K02 / 통과

- 질문 이해: `{"types":["negative_review_spike"],"products":[],"categories":[],"topics":["배송"],"period":{"event":null,"year":null,"month":null,"season":null,"recent":false,"other":null},"status":"ok","broad":false}`

요약  
[K02] 쇼핑몰 전체의 배송 부정 리뷰 비율이 평소 3.4%에서 이 기간 13.6%로 늘었습니다. 같은 시기에 함께 변한 것은 주문부터 출고까지 0.9일 → 1.5일입니다 (증명된 원인은 아닙니다). 해당 기간 출고 물량과 택배사별 소요일을 확인하고, 다음 연휴에는 도착 예정일을 미리 늘려 안내하세요.

**3회** 진단: K02 / 통과

- 질문 이해: `{"types":["negative_review_spike"],"products":[],"categories":[],"topics":["배송"],"period":{"event":null,"year":null,"month":null,"season":null,"recent":false,"other":null},"status":"ok","broad":false}`

요약  
[K02] 쇼핑몰 전체의 배송 부정 리뷰 비율이 평소 3.4%에서 이 기간 13.6%로 늘었습니다. 같은 시기에 함께 변한 것은 주문부터 출고까지 0.9일 → 1.5일입니다 (증명된 원인은 아닙니다). 해당 기간 출고 물량과 택배사별 소요일을 확인하고, 다음 연휴에는 도착 예정일을 미리 늘려 안내하세요.


## 3. 화장품 요즘 잘 나가?

**1회** 진단: K10 / 통과

- 질문 이해: `{"types":["category_growth","category_decline"],"products":[],"categories":["뷰티"],"topics":[],"period":{"event":null,"year":null,"month":null,"season":null,"recent":true,"other":null},"status":"ok","broad":false}`

요약  
[K10] 뷰티의 전체 판매 중 비중이 1년 전 20.3%에서 최근 32.0%로 늘었습니다. 원인은 모릅니다 — 함께 변했는지 확인한 항목은 없습니다. 잘 팔리는 상품 위주로 재고와 기획전을 늘려 보세요.

**2회** 진단: K10 / 통과

- 질문 이해: `{"types":["category_growth","category_decline"],"products":[],"categories":["뷰티"],"topics":[],"period":{"event":null,"year":null,"month":null,"season":null,"recent":true,"other":null},"status":"ok","broad":false}`

요약  
[K10] 뷰티의 전체 판매 중 비중이 1년 전 20.3%에서 최근 32.0%로 늘었습니다. 원인은 모릅니다 — 함께 변했는지 확인한 항목은 없습니다. 잘 팔리는 상품 위주로 재고와 기획전을 늘려 보세요.

**3회** 진단: K10 / 통과

- 질문 이해: `{"types":["category_growth","category_decline"],"products":[],"categories":["뷰티"],"topics":[],"period":{"event":null,"year":null,"month":null,"season":null,"recent":true,"other":null},"status":"ok","broad":false}`

요약  
[K10] 뷰티의 전체 판매 중 비중이 1년 전 20.3%에서 최근 32.0%로 늘었습니다. 원인은 모릅니다 — 함께 변했는지 확인한 항목은 없습니다. 잘 팔리는 상품 위주로 재고와 기획전을 늘려 보세요.


## 4. 작년 11월에 주문 왜 튀었어

**1회** 진단: K08 / 통과

- 질문 이해: `{"types":["promotion"],"products":[],"categories":[],"topics":[],"period":{"event":null,"year":"작년","month":11,"season":null,"recent":false,"other":null},"status":"ok","broad":false}`

요약  
[K08] 2025-11-17 ~ 2025-11-30 행사에서 하루 평균 주문이 행사 전 32.4건에서 행사 중 55.1건으로 늘었습니다. 할인 적용 비율이 12%에서 73%로 오른 기간과 주문 증가 기간이 일치합니다 (증명된 원인은 아닙니다). 할인액을 뺀 마진까지 비교해 다음 행사의 할인율을 정하세요.

**2회** 진단: K08 / 통과

- 질문 이해: `{"types":["promotion"],"products":[],"categories":[],"topics":[],"period":{"event":null,"year":"작년","month":11,"season":null,"recent":false,"other":null},"status":"ok","broad":false}`

요약  
[K08] 2025-11-17 ~ 2025-11-30 행사에서 하루 평균 주문이 행사 전 32.4건에서 행사 중 55.1건으로 늘었습니다. 할인 적용 비율이 12%에서 73%로 오른 기간과 주문 증가 기간이 일치합니다 (증명된 원인은 아닙니다). 할인액을 뺀 마진까지 비교해 다음 행사의 할인율을 정하세요.

**3회** 진단: K08 / 통과

- 질문 이해: `{"types":["promotion"],"products":[],"categories":[],"topics":[],"period":{"event":null,"year":"작년","month":11,"season":null,"recent":false,"other":null},"status":"ok","broad":false}`

요약  
[K08] 2025-11-17 ~ 2025-11-30 행사에서 하루 평균 주문이 행사 전 32.4건에서 행사 중 55.1건으로 늘었습니다. 할인 적용 비율이 12%에서 73%로 오른 기간과 주문 증가 기간이 일치합니다 (증명된 원인은 아닙니다). 할인액을 뺀 마진까지 비교해 다음 행사의 할인율을 정하세요.


## 5. 여름에 뭐가 제일 잘 팔려

**1회** 진단: K07 / 통과

- 질문 이해: `{"types":["category_seasonality"],"products":[],"categories":[],"topics":[],"period":{"event":null,"year":null,"month":null,"season":"여름","recent":false,"other":null},"status":"ok","broad":false}`

요약  
[K07] 여름가전의 전체 판매 중 비중은 6~8월에 38.8%, 다른 달에 19.3%입니다. 원인은 모릅니다 — 함께 변했는지 확인한 항목은 없습니다. 6월 전에 재고와 광고를 준비하세요.

**2회** 진단: K07 / 통과

- 질문 이해: `{"types":["category_seasonality"],"products":[],"categories":[],"topics":[],"period":{"event":null,"year":null,"month":null,"season":"여름","recent":false,"other":null},"status":"ok","broad":false}`

요약  
[K07] 여름가전의 전체 판매 중 비중은 6~8월에 38.8%, 다른 달에 19.3%입니다. 원인은 모릅니다 — 함께 변했는지 확인한 항목은 없습니다. 6월 전에 재고와 광고를 준비하세요.

**3회** 진단: K07 / 통과

- 질문 이해: `{"types":["category_seasonality"],"products":[],"categories":[],"topics":[],"period":{"event":null,"year":null,"month":null,"season":"여름","recent":false,"other":null},"status":"ok","broad":false}`

요약  
[K07] 여름가전의 전체 판매 중 비중은 6~8월에 38.8%, 다른 달에 19.3%입니다. 원인은 모릅니다 — 함께 변했는지 확인한 항목은 없습니다. 6월 전에 재고와 광고를 준비하세요.


## 6. 슬렉스 후기 왜 안좋음

**1회** 진단: K01 / 통과

- 질문 이해: `{"types":["quality_issue","delivery_complaint","product_complaint","chronic_complaint"],"products":["P0008"],"categories":[],"topics":[],"period":{"event":null,"year":null,"month":null,"season":null,"recent":false,"other":null},"status":"ok","broad":false}`

요약  
[K01] 슬림 스트레이트 슬랙스의 사이즈 및 사용성 부정 리뷰 비율은 24.6%로, 패션의류 다른 상품(7.2%)보다 높습니다. 원인은 모릅니다 — 다른 상품과의 비교라서, 시기에 따라 함께 변한 항목은 확인하지 않았습니다. 실제 상품을 재서 상세 페이지의 치수표와 비교하고, 다르면 안내를 먼저 고치세요.

**2회** 진단: K01 / 통과

- 질문 이해: `{"types":["delivery_complaint","quality_issue","product_complaint","chronic_complaint"],"products":["P0008"],"categories":[],"topics":[],"period":{"event":null,"year":null,"month":null,"season":null,"recent":false,"other":null},"status":"ok","broad":false}`

요약  
[K01] 슬림 스트레이트 슬랙스의 사이즈 및 사용성 부정 리뷰 비율은 24.6%로, 패션의류 다른 상품(7.2%)보다 높습니다. 원인은 모릅니다 — 다른 상품과의 비교라서, 시기에 따라 함께 변한 항목은 확인하지 않았습니다. 실제 상품을 재서 상세 페이지의 치수표와 비교하고, 다르면 안내를 먼저 고치세요.

**3회** 진단: K01 / 통과

- 질문 이해: `{"types":["delivery_complaint","quality_issue","product_complaint","chronic_complaint"],"products":["P0008"],"categories":[],"topics":[],"period":{"event":null,"year":null,"month":null,"season":null,"recent":false,"other":null},"status":"ok","broad":false}`

요약  
[K01] 슬림 스트레이트 슬랙스의 사이즈 및 사용성 부정 리뷰 비율은 24.6%로, 패션의류 다른 상품(7.2%)보다 높습니다. 원인은 모릅니다 — 다른 상품과의 비교라서, 시기에 따라 함께 변한 항목은 확인하지 않았습니다. 실제 상품을 재서 상세 페이지의 치수표와 비교하고, 다르면 안내를 먼저 고치세요.


## 7. 단골이 주문에서 차지하는 비중 어느정도야

**1회** 진단: K12 / 통과

- 질문 이해: `{"types":["repeat_purchase_gap"],"products":[],"categories":[],"topics":[],"period":{"event":null,"year":null,"month":null,"season":null,"recent":false,"other":null},"status":"ok","broad":false}`

요약  
[K12] 상위 20% 고객의 주문 비중은 55.4%입니다. 원인은 모릅니다 — 함께 변했는지 확인한 항목은 없습니다. 상위 고객이 첫 구매에서 산 상품을 신규 고객에게 먼저 보여 주세요.

**2회** 진단: K12 / 통과

- 질문 이해: `{"types":["repeat_purchase_gap"],"products":[],"categories":[],"topics":[],"period":{"event":null,"year":null,"month":null,"season":null,"recent":false,"other":null},"status":"ok","broad":false}`

요약  
[K12] 상위 20% 고객의 주문 비중은 55.4%입니다. 원인은 모릅니다 — 함께 변했는지 확인한 항목은 없습니다. 상위 고객이 첫 구매에서 산 상품을 신규 고객에게 먼저 보여 주세요.

**3회** 진단: K12 / 통과

- 질문 이해: `{"types":["repeat_purchase_gap"],"products":[],"categories":[],"topics":[],"period":{"event":null,"year":null,"month":null,"season":null,"recent":false,"other":null},"status":"ok","broad":false}`

요약  
[K12] 상위 20% 고객의 주문 비중은 55.4%입니다. 원인은 모릅니다 — 함께 변했는지 확인한 항목은 없습니다. 상위 고객이 첫 구매에서 산 상품을 신규 고객에게 먼저 보여 주세요.


## 8. 별점은 높은데 욕하는 후기도 있나

**1회** 진단: K13 / 통과

- 질문 이해: `{"types":["high_rating_complaint"],"products":[],"categories":[],"topics":[],"period":{"event":null,"year":null,"month":null,"season":null,"recent":false,"other":null},"status":"ok","broad":false}`

요약  
[K13] 별점 4~5점 리뷰의 10.8%에 불만이 담겨 있습니다. 원인은 모릅니다 — 함께 변했는지 확인한 항목은 없습니다. 별점과 별개로 불만이 담긴 리뷰를 따로 모아 보세요.

**2회** 진단: K13 / 통과

- 질문 이해: `{"types":["high_rating_complaint"],"products":[],"categories":[],"topics":[],"period":{"event":null,"year":null,"month":null,"season":null,"recent":false,"other":null},"status":"ok","broad":false}`

요약  
[K13] 별점 4~5점 리뷰의 10.8%에 불만이 담겨 있습니다. 원인은 모릅니다 — 함께 변했는지 확인한 항목은 없습니다. 별점과 별개로 불만이 담긴 리뷰를 따로 모아 보세요.

**3회** 진단: K13 / 통과

- 질문 이해: `{"types":["high_rating_complaint"],"products":[],"categories":[],"topics":[],"period":{"event":null,"year":null,"month":null,"season":null,"recent":false,"other":null},"status":"ok","broad":false}`

요약  
[K13] 별점 4~5점 리뷰의 10.8%에 불만이 담겨 있습니다. 원인은 모릅니다 — 함께 변했는지 확인한 항목은 없습니다. 별점과 별개로 불만이 담긴 리뷰를 따로 모아 보세요.


## 9. 처음 산 사람이랑 또 산 사람이랑 쓰는 돈 달라?

**1회** 진단: K14 / 통과

- 질문 이해: `{"types":["new_vs_existing"],"products":[],"categories":[],"topics":[],"period":{"event":null,"year":null,"month":null,"season":null,"recent":false,"other":null},"status":"ok","broad":false}`

요약  
[K14] 평균 주문 금액(천원)은 첫 구매 71.0천원, 재구매 91.3천원입니다. 원인은 모릅니다 — 함께 변했는지 확인한 항목은 없습니다. 첫 구매 뒤 함께 사기 좋은 상품을 추천해 보세요.

**2회** 진단: K14 / 통과

- 질문 이해: `{"types":["new_vs_existing"],"products":[],"categories":[],"topics":[],"period":{"event":null,"year":null,"month":null,"season":null,"recent":false,"other":null},"status":"ok","broad":false}`

요약  
[K14] 평균 주문 금액(천원)은 첫 구매 71.0천원, 재구매 91.3천원입니다. 원인은 모릅니다 — 함께 변했는지 확인한 항목은 없습니다. 첫 구매 뒤 함께 사기 좋은 상품을 추천해 보세요.

**3회** 진단: K14 / 통과

- 질문 이해: `{"types":["new_vs_existing"],"products":[],"categories":[],"topics":[],"period":{"event":null,"year":null,"month":null,"season":null,"recent":false,"other":null},"status":"ok","broad":false}`

요약  
[K14] 평균 주문 금액(천원)은 첫 구매 71.0천원, 재구매 91.3천원입니다. 원인은 모릅니다 — 함께 변했는지 확인한 항목은 없습니다. 첫 구매 뒤 함께 사기 좋은 상품을 추천해 보세요.


## 10. 어디서 들어온 손님이 제일 잘 사?

**1회** 진단: K11 / 통과

- 질문 이해: `{"types":["channel_conversion_gap"],"products":[],"categories":[],"topics":[],"period":{"event":null,"year":null,"month":null,"season":null,"recent":false,"other":null},"status":"ok","broad":false}`

요약  
[K11] 구매 전환율은 이메일 6.0%, 직접방문 5.6%, 검색 4.7%, 제휴 3.3%, SNS광고 1.9%입니다. 원인은 모릅니다 — 함께 변했는지 확인한 항목은 없습니다. SNS광고의 도착 페이지를 두 가지로 나눠 시험해 보세요.

**2회** 진단: K11 / 통과

- 질문 이해: `{"types":["channel_conversion_gap"],"products":[],"categories":[],"topics":[],"period":{"event":null,"year":null,"month":null,"season":null,"recent":false,"other":null},"status":"ok","broad":false}`

요약  
[K11] 구매 전환율은 이메일 6.0%, 직접방문 5.6%, 검색 4.7%, 제휴 3.3%, SNS광고 1.9%입니다. 원인은 모릅니다 — 함께 변했는지 확인한 항목은 없습니다. SNS광고의 도착 페이지를 두 가지로 나눠 시험해 보세요.

**3회** 진단: K11 / 통과

- 질문 이해: `{"types":["channel_conversion_gap"],"products":[],"categories":[],"topics":[],"period":{"event":null,"year":null,"month":null,"season":null,"recent":false,"other":null},"status":"ok","broad":false}`

요약  
[K11] 구매 전환율은 이메일 6.0%, 직접방문 5.6%, 검색 4.7%, 제휴 3.3%, SNS광고 1.9%입니다. 원인은 모릅니다 — 함께 변했는지 확인한 항목은 없습니다. SNS광고의 도착 페이지를 두 가지로 나눠 시험해 보세요.


## 11. 올해 2월에 후기 왜이리 험악했어

**1회** 진단: K02 / 통과

- 질문 이해: `{"types":["negative_review_spike"],"products":[],"categories":[],"topics":[],"period":{"event":null,"year":"올해","month":2,"season":null,"recent":false,"other":null},"status":"ok","broad":false}`

요약  
[K02] 쇼핑몰 전체의 배송 부정 리뷰 비율이 평소 3.4%에서 이 기간 13.6%로 늘었습니다. 같은 시기에 함께 변한 것은 주문부터 출고까지 0.9일 → 1.5일입니다 (증명된 원인은 아닙니다). 해당 기간 출고 물량과 택배사별 소요일을 확인하고, 다음 연휴에는 도착 예정일을 미리 늘려 안내하세요.

**2회** 진단: K02 / 통과

- 질문 이해: `{"types":["negative_review_spike"],"products":[],"categories":[],"topics":[],"period":{"event":null,"year":"올해","month":2,"season":null,"recent":false,"other":null},"status":"ok","broad":false}`

요약  
[K02] 쇼핑몰 전체의 배송 부정 리뷰 비율이 평소 3.4%에서 이 기간 13.6%로 늘었습니다. 같은 시기에 함께 변한 것은 주문부터 출고까지 0.9일 → 1.5일입니다 (증명된 원인은 아닙니다). 해당 기간 출고 물량과 택배사별 소요일을 확인하고, 다음 연휴에는 도착 예정일을 미리 늘려 안내하세요.

**3회** 진단: K02 / 통과

- 질문 이해: `{"types":["negative_review_spike"],"products":[],"categories":[],"topics":[],"period":{"event":null,"year":"올해","month":2,"season":null,"recent":false,"other":null},"status":"ok","broad":false}`

요약  
[K02] 쇼핑몰 전체의 배송 부정 리뷰 비율이 평소 3.4%에서 이 기간 13.6%로 늘었습니다. 같은 시기에 함께 변한 것은 주문부터 출고까지 0.9일 → 1.5일입니다 (증명된 원인은 아닙니다). 해당 기간 출고 물량과 택배사별 소요일을 확인하고, 다음 연휴에는 도착 예정일을 미리 늘려 안내하세요.


## 12. 재고 얼마나 남았어?

**1회** 진단: 없음 / 통과

- 질문 이해: `{"types":[],"products":[],"categories":[],"topics":[],"period":{"event":null,"year":null,"month":null,"season":null,"recent":false,"other":null},"status":"not_in_data","broad":false}`

관련 진단이 없습니다.  
이 데이터에 없는 내용이라 답할 수 없습니다.

**2회** 진단: 없음 / 통과

- 질문 이해: `{"types":[],"products":[],"categories":[],"topics":[],"period":{"event":null,"year":null,"month":null,"season":null,"recent":false,"other":null},"status":"not_in_data","broad":false}`

관련 진단이 없습니다.  
이 데이터에 없는 내용이라 답할 수 없습니다.

**3회** 진단: 없음 / 통과

- 질문 이해: `{"types":[],"products":[],"categories":[],"topics":[],"period":{"event":null,"year":null,"month":null,"season":null,"recent":false,"other":null},"status":"not_in_data","broad":false}`

관련 진단이 없습니다.  
이 데이터에 없는 내용이라 답할 수 없습니다.


## 13. 포장 터져서 온거 신고 몇건이야

**1회** 진단: 없음 / 통과

- 질문 이해: `{"types":[],"products":[],"categories":[],"topics":["포장"],"period":{"event":null,"year":null,"month":null,"season":null,"recent":false,"other":null},"status":"not_in_data","broad":false}`

관련 진단이 없습니다.  
이 데이터에 없는 내용이라 답할 수 없습니다.

**2회** 진단: 없음 / 통과

- 질문 이해: `{"types":[],"products":[],"categories":[],"topics":["포장"],"period":{"event":null,"year":null,"month":null,"season":null,"recent":false,"other":null},"status":"not_in_data","broad":false}`

관련 진단이 없습니다.  
이 데이터에 없는 내용이라 답할 수 없습니다.

**3회** 진단: 없음 / 통과

- 질문 이해: `{"types":[],"products":[],"categories":[],"topics":["포장"],"period":{"event":null,"year":null,"month":null,"season":null,"recent":false,"other":null},"status":"not_in_data","broad":false}`

관련 진단이 없습니다.  
이 데이터에 없는 내용이라 답할 수 없습니다.


## 14. 선풍기 시끄럽다는 말 있어?

**1회** 진단: 없음 / 통과

- 질문 이해: `{"types":["quality_issue","product_complaint","chronic_complaint"],"products":["P0061","P0062","P0064","P0065","P0066","P0067","P0069"],"categories":[],"topics":["상품 품질"],"period":{"event":null,"year":null,"month":null,"season":null,"recent":false,"other":null},"status":"ok","broad":false}`

접이식 탁상 선풍기, BLDC 스탠드 선풍기, 휴대용 손선풍기 등의 상품 품질 불만에서는 뚜렷한 문제를 찾지 못했습니다. 문제가 없다는 뜻은 아닙니다.

**2회** 진단: 없음 / 통과

- 질문 이해: `{"types":["quality_issue","product_complaint","chronic_complaint"],"products":["P0061","P0062","P0064","P0065","P0066","P0067","P0069"],"categories":[],"topics":["상품 품질"],"period":{"event":null,"year":null,"month":null,"season":null,"recent":false,"other":null},"status":"ok","broad":false}`

접이식 탁상 선풍기, BLDC 스탠드 선풍기, 휴대용 손선풍기 등의 상품 품질 불만에서는 뚜렷한 문제를 찾지 못했습니다. 문제가 없다는 뜻은 아닙니다.

**3회** 진단: 없음 / 통과

- 질문 이해: `{"types":["quality_issue","product_complaint","chronic_complaint"],"products":["P0061","P0062","P0064","P0065","P0066","P0067","P0069"],"categories":[],"topics":["상품 품질"],"period":{"event":null,"year":null,"month":null,"season":null,"recent":false,"other":null},"status":"ok","broad":false}`

접이식 탁상 선풍기, BLDC 스탠드 선풍기, 휴대용 손선풍기 등의 상품 품질 불만에서는 뚜렷한 문제를 찾지 못했습니다. 문제가 없다는 뜻은 아닙니다.


## 15. 이불 추천해줘

**1회** 진단: 없음 / 통과

- 질문 이해: `{"types":[],"products":["P0025"],"categories":[],"topics":[],"period":{"event":null,"year":null,"month":null,"season":null,"recent":false,"other":null},"status":"not_in_data","broad":false}`

관련 진단이 없습니다.  
이 데이터에 없는 내용이라 답할 수 없습니다.

**2회** 진단: 없음 / 통과

- 질문 이해: `{"types":[],"products":["P0025"],"categories":[],"topics":[],"period":{"event":null,"year":null,"month":null,"season":null,"recent":false,"other":null},"status":"not_in_data","broad":false}`

관련 진단이 없습니다.  
이 데이터에 없는 내용이라 답할 수 없습니다.

**3회** 진단: 없음 / 통과

- 질문 이해: `{"types":[],"products":["P0025"],"categories":[],"topics":[],"period":{"event":null,"year":null,"month":null,"season":null,"recent":false,"other":null},"status":"not_in_data","broad":false}`

관련 진단이 없습니다.  
이 데이터에 없는 내용이라 답할 수 없습니다.

