# 질문별 LLM 실행 결과

`python evaluate_answers.py --llm`이 만든 파일. 모델 `claude-sonnet-5-6`, 질문 파일 `questions_final2.csv`, 질문마다 3번 실행했다.

- linked: 회차별 2 / 2 / 2, 3번 모두 통과 2 (문항 2)
- unknown: 회차별 8 / 8 / 9, 3번 모두 통과 8 (문항 10)
- none: 회차별 8 / 8 / 8, 3번 모두 통과 8 (문항 8)
- 전체: 회차별 18 / 18 / 19, 3번 모두 통과 18 (문항 20)
- 통과한 실행 55/60번, none 질문에 진단을 내놓은 실행 0번, 되물은 실행 0번
- 3번의 결과가 서로 달랐던 질문: 12
- 질문 하나당 평균 2.1초 (가장 오래 5.7초)
- 낱말 방식으로 돌아간 실행 0번
- 호출 60번, 입력 토큰 286659, 출력 토큰 11961

| # | 질문 | 1회 | 2회 | 3회 | 틀린 이유 |
|---|---|---|---|---|---|
| 1 | 키보드는 언제부터 안 팔리기 시작했어 | K03 O | K03 O | K03 O |  |
| 2 | 올봄에 허브 산 사람들 반응 어땠어 | K04 O | K04 O | K04 O |  |
| 3 | 6월 할인전 때 주문 좀 늘었나 | K09 O | K09 O | K09 O |  |
| 4 | 출고가 늦어진 상품 있어? | K05 O | K05 O | K05 O |  |
| 5 | 작년보다 비중 줄어든 카테고리 어디야 | K06 O | K06 O | K06 O |  |
| 6 | 패션쪽에서 계속 나오는 불만 뭐야 | K01 O | K01 O | K01 O |  |
| 7 | 광고로 들어온 사람들 실제로 사긴 해? | K11 O | K11 O | K11 O |  |
| 8 | 발길 끊은 고객 몇명쯤이야 | 없음 X | 없음 X | 없음 X | 찾지 못함 |
| 9 | 별 다섯개 준 사람도 불만 있어? | K13 O | K13 O | K13 O |  |
| 10 | 손님 몇프로가 주문 대부분을 만들어? | K12 O | K12 O | K12 O |  |
| 11 | 더울때 잘나가는 카테고리 뭐야 | K07 O | K07 O | K07 O |  |
| 12 | 스킨케어 쪽 작년보다 늘었어? | 없음 X | 없음 X | K10 O | 찾지 못함 |
| 13 | 립밤 뜯겨서 왔다는 후기 있어? | 없음 O | 없음 O | 없음 O |  |
| 14 | 서큘레이터 고장 많나 | 없음 O | 없음 O | 없음 O |  |
| 15 | 내일 비 와? | 없음 O | 없음 O | 없음 O |  |
| 16 | 제일 마진 좋은 상품 뭐야 | 없음 O | 없음 O | 없음 O |  |
| 17 | 블프 때 환불 몇건 들어왔어 | 없음 O | 없음 O | 없음 O |  |
| 18 | 작년 여름에 키보드 판매 떨어졌었나 | 없음 O | 없음 O | 없음 O |  |
| 19 | 수건 후기 어때 | 없음 O | 없음 O | 없음 O |  |
| 20 | 세금 신고 언제까지야 | 없음 O | 없음 O | 없음 O |  |

## 1. 키보드는 언제부터 안 팔리기 시작했어

**1회** 진단: K03 / 통과

- 질문 이해: `{"types":["product_sales_decline"],"products":["P0085"],"categories":[],"topics":[],"period":{"event":null,"year":null,"month":null,"season":null,"recent":false,"other":null},"status":"ok","broad":false}`

요약  
[K03] 저소음 키보드의 카테고리 내 판매 비중이 19.7%에서 11.2%로 줄었습니다. 원인은 모릅니다 — 확인한 항목 중 뚜렷하게 함께 변한 것은 없습니다. 같은 시기에 나온 경쟁 상품과 쇼핑몰 안 노출 위치가 바뀌었는지 확인하세요.

**2회** 진단: K03 / 통과

- 질문 이해: `{"types":["product_sales_decline"],"products":["P0085"],"categories":[],"topics":[],"period":{"event":null,"year":null,"month":null,"season":null,"recent":false,"other":null},"status":"ok","broad":false}`

요약  
[K03] 저소음 키보드의 카테고리 내 판매 비중이 19.7%에서 11.2%로 줄었습니다. 원인은 모릅니다 — 확인한 항목 중 뚜렷하게 함께 변한 것은 없습니다. 같은 시기에 나온 경쟁 상품과 쇼핑몰 안 노출 위치가 바뀌었는지 확인하세요.

**3회** 진단: K03 / 통과

- 질문 이해: `{"types":["product_sales_decline"],"products":["P0085"],"categories":[],"topics":[],"period":{"event":null,"year":null,"month":null,"season":null,"recent":false,"other":null},"status":"ok","broad":false}`

요약  
[K03] 저소음 키보드의 카테고리 내 판매 비중이 19.7%에서 11.2%로 줄었습니다. 원인은 모릅니다 — 확인한 항목 중 뚜렷하게 함께 변한 것은 없습니다. 같은 시기에 나온 경쟁 상품과 쇼핑몰 안 노출 위치가 바뀌었는지 확인하세요.


## 2. 올봄에 허브 산 사람들 반응 어땠어

**1회** 진단: K04 / 통과

- 질문 이해: `{"types":[],"products":["P0091"],"categories":[],"topics":[],"period":{"event":null,"year":"올해","month":null,"season":"봄","recent":false,"other":null},"status":"ok","broad":false}`

요약  
[K04] 7in1 USB 허브의 상품 품질 부정 리뷰 비율이 평소 4.8%에서 이 기간 35.9%로 늘었습니다. 원인은 모릅니다 — 함께 변한 것은 반품률 5.1% → 10.8%입니다. 이 기간에 나간 물량의 생산분을 확인하고, 불량이 확인되면 같은 생산분의 출고를 멈추세요.

**2회** 진단: K04 / 통과

- 질문 이해: `{"types":[],"products":["P0091"],"categories":[],"topics":[],"period":{"event":null,"year":"올해","month":null,"season":"봄","recent":false,"other":null},"status":"ok","broad":false}`

요약  
[K04] 7in1 USB 허브의 상품 품질 부정 리뷰 비율이 평소 4.8%에서 이 기간 35.9%로 늘었습니다. 원인은 모릅니다 — 함께 변한 것은 반품률 5.1% → 10.8%입니다. 이 기간에 나간 물량의 생산분을 확인하고, 불량이 확인되면 같은 생산분의 출고를 멈추세요.

**3회** 진단: K04 / 통과

- 질문 이해: `{"types":[],"products":["P0091"],"categories":[],"topics":[],"period":{"event":null,"year":"올해","month":null,"season":"봄","recent":false,"other":null},"status":"ok","broad":false}`

요약  
[K04] 7in1 USB 허브의 상품 품질 부정 리뷰 비율이 평소 4.8%에서 이 기간 35.9%로 늘었습니다. 원인은 모릅니다 — 함께 변한 것은 반품률 5.1% → 10.8%입니다. 이 기간에 나간 물량의 생산분을 확인하고, 불량이 확인되면 같은 생산분의 출고를 멈추세요.


## 3. 6월 할인전 때 주문 좀 늘었나

**1회** 진단: K09 / 통과

- 질문 이해: `{"types":["promotion"],"products":[],"categories":[],"topics":[],"period":{"event":null,"year":null,"month":6,"season":null,"recent":false,"other":null},"status":"ok","broad":false}`

요약  
[K09] 2026-06-15 ~ 2026-06-28 행사에서 하루 평균 주문이 행사 전 32.7건에서 행사 중 50.5건으로 늘었습니다. 할인 적용 비율이 12%에서 73%로 오른 기간과 주문 증가 기간이 일치합니다 (증명된 원인은 아닙니다). 할인액을 뺀 마진까지 비교해 다음 행사의 할인율을 정하세요.

**2회** 진단: K09 / 통과

- 질문 이해: `{"types":["promotion"],"products":[],"categories":[],"topics":[],"period":{"event":null,"year":null,"month":6,"season":null,"recent":false,"other":null},"status":"ok","broad":false}`

요약  
[K09] 2026-06-15 ~ 2026-06-28 행사에서 하루 평균 주문이 행사 전 32.7건에서 행사 중 50.5건으로 늘었습니다. 할인 적용 비율이 12%에서 73%로 오른 기간과 주문 증가 기간이 일치합니다 (증명된 원인은 아닙니다). 할인액을 뺀 마진까지 비교해 다음 행사의 할인율을 정하세요.

**3회** 진단: K09 / 통과

- 질문 이해: `{"types":["promotion"],"products":[],"categories":[],"topics":[],"period":{"event":null,"year":null,"month":6,"season":null,"recent":false,"other":null},"status":"ok","broad":false}`

요약  
[K09] 2026-06-15 ~ 2026-06-28 행사에서 하루 평균 주문이 행사 전 32.7건에서 행사 중 50.5건으로 늘었습니다. 할인 적용 비율이 12%에서 73%로 오른 기간과 주문 증가 기간이 일치합니다 (증명된 원인은 아닙니다). 할인액을 뺀 마진까지 비교해 다음 행사의 할인율을 정하세요.


## 4. 출고가 늦어진 상품 있어?

**1회** 진단: K05 / 통과

- 질문 이해: `{"types":["delivery_complaint"],"products":[],"categories":[],"topics":["배송"],"period":{"event":null,"year":null,"month":null,"season":null,"recent":false,"other":null},"status":"ok","broad":false}`

요약  
[K05] 조립식 5단 선반의 배송 부정 리뷰 비율이 평소 4.6%에서 이 기간 50.0%로 늘었습니다. 같은 시기에 함께 변한 것은 주문부터 출고까지 0.9일 → 3.5일입니다 (증명된 원인은 아닙니다). 이 상품의 재고 위치와 출고 대기 기록을 확인하고, 상세 페이지의 도착 예정일을 실제에 맞추세요.

**2회** 진단: K05 / 통과

- 질문 이해: `{"types":["delivery_complaint"],"products":[],"categories":[],"topics":["배송"],"period":{"event":null,"year":null,"month":null,"season":null,"recent":false,"other":null},"status":"ok","broad":false}`

요약  
[K05] 조립식 5단 선반의 배송 부정 리뷰 비율이 평소 4.6%에서 이 기간 50.0%로 늘었습니다. 같은 시기에 함께 변한 것은 주문부터 출고까지 0.9일 → 3.5일입니다 (증명된 원인은 아닙니다). 이 상품의 재고 위치와 출고 대기 기록을 확인하고, 상세 페이지의 도착 예정일을 실제에 맞추세요.

**3회** 진단: K05 / 통과

- 질문 이해: `{"types":["delivery_complaint"],"products":[],"categories":[],"topics":["배송"],"period":{"event":null,"year":null,"month":null,"season":null,"recent":false,"other":null},"status":"ok","broad":false}`

요약  
[K05] 조립식 5단 선반의 배송 부정 리뷰 비율이 평소 4.6%에서 이 기간 50.0%로 늘었습니다. 같은 시기에 함께 변한 것은 주문부터 출고까지 0.9일 → 3.5일입니다 (증명된 원인은 아닙니다). 이 상품의 재고 위치와 출고 대기 기록을 확인하고, 상세 페이지의 도착 예정일을 실제에 맞추세요.


## 5. 작년보다 비중 줄어든 카테고리 어디야

**1회** 진단: K06 / 통과

- 질문 이해: `{"types":["category_decline"],"products":[],"categories":[],"topics":[],"period":{"event":null,"year":null,"month":null,"season":null,"recent":false,"other":null},"status":"ok","broad":false}`

요약  
[K06] 홈리빙의 전체 판매 중 비중이 1년 전 19.5%에서 최근 15.0%로 줄었습니다. 원인은 모릅니다 — 함께 변했는지 확인한 항목은 없습니다. 판매가 준 상품부터 가격과 상세 페이지를 점검하세요.

**2회** 진단: K06 / 통과

- 질문 이해: `{"types":["category_decline"],"products":[],"categories":[],"topics":[],"period":{"event":null,"year":null,"month":null,"season":null,"recent":false,"other":null},"status":"ok","broad":false}`

요약  
[K06] 홈리빙의 전체 판매 중 비중이 1년 전 19.5%에서 최근 15.0%로 줄었습니다. 원인은 모릅니다 — 함께 변했는지 확인한 항목은 없습니다. 판매가 준 상품부터 가격과 상세 페이지를 점검하세요.

**3회** 진단: K06 / 통과

- 질문 이해: `{"types":["category_decline"],"products":[],"categories":[],"topics":[],"period":{"event":null,"year":null,"month":null,"season":null,"recent":false,"other":null},"status":"ok","broad":false}`

요약  
[K06] 홈리빙의 전체 판매 중 비중이 1년 전 19.5%에서 최근 15.0%로 줄었습니다. 원인은 모릅니다 — 함께 변했는지 확인한 항목은 없습니다. 판매가 준 상품부터 가격과 상세 페이지를 점검하세요.


## 6. 패션쪽에서 계속 나오는 불만 뭐야

**1회** 진단: K01 / 통과

- 질문 이해: `{"types":["chronic_complaint"],"products":[],"categories":["패션의류"],"topics":[],"period":{"event":null,"year":null,"month":null,"season":null,"recent":false,"other":null},"status":"ok","broad":false}`

요약  
[K01] 슬림 스트레이트 슬랙스의 사이즈 및 사용성 부정 리뷰 비율은 24.6%로, 패션의류 다른 상품(7.2%)보다 높습니다. 원인은 모릅니다 — 다른 상품과의 비교라서, 시기에 따라 함께 변한 항목은 확인하지 않았습니다. 실제 상품을 재서 상세 페이지의 치수표와 비교하고, 다르면 안내를 먼저 고치세요.

**2회** 진단: K01 / 통과

- 질문 이해: `{"types":["chronic_complaint"],"products":[],"categories":["패션의류"],"topics":[],"period":{"event":null,"year":null,"month":null,"season":null,"recent":false,"other":null},"status":"ok","broad":false}`

요약  
[K01] 슬림 스트레이트 슬랙스의 사이즈 및 사용성 부정 리뷰 비율은 24.6%로, 패션의류 다른 상품(7.2%)보다 높습니다. 원인은 모릅니다 — 다른 상품과의 비교라서, 시기에 따라 함께 변한 항목은 확인하지 않았습니다. 실제 상품을 재서 상세 페이지의 치수표와 비교하고, 다르면 안내를 먼저 고치세요.

**3회** 진단: K01 / 통과

- 질문 이해: `{"types":["chronic_complaint"],"products":[],"categories":["패션의류"],"topics":[],"period":{"event":null,"year":null,"month":null,"season":null,"recent":false,"other":null},"status":"ok","broad":false}`

요약  
[K01] 슬림 스트레이트 슬랙스의 사이즈 및 사용성 부정 리뷰 비율은 24.6%로, 패션의류 다른 상품(7.2%)보다 높습니다. 원인은 모릅니다 — 다른 상품과의 비교라서, 시기에 따라 함께 변한 항목은 확인하지 않았습니다. 실제 상품을 재서 상세 페이지의 치수표와 비교하고, 다르면 안내를 먼저 고치세요.


## 7. 광고로 들어온 사람들 실제로 사긴 해?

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


## 8. 발길 끊은 고객 몇명쯤이야

**1회** 진단: 없음 / 실패: 찾지 못함

- 질문 이해: `{"types":[],"products":[],"categories":[],"topics":[],"period":{"event":null,"year":null,"month":null,"season":null,"recent":false,"other":null},"status":"not_in_data","broad":false}`

관련 진단이 없습니다.  
이 데이터에 없는 내용이라 답할 수 없습니다.

**2회** 진단: 없음 / 실패: 찾지 못함

- 질문 이해: `{"types":[],"products":[],"categories":[],"topics":[],"period":{"event":null,"year":null,"month":null,"season":null,"recent":false,"other":null},"status":"not_in_data","broad":false}`

관련 진단이 없습니다.  
이 데이터에 없는 내용이라 답할 수 없습니다.

**3회** 진단: 없음 / 실패: 찾지 못함

- 질문 이해: `{"types":[],"products":[],"categories":[],"topics":[],"period":{"event":null,"year":null,"month":null,"season":null,"recent":false,"other":null},"status":"not_in_data","broad":false}`

관련 진단이 없습니다.  
이 데이터에 없는 내용이라 답할 수 없습니다.


## 9. 별 다섯개 준 사람도 불만 있어?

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


## 10. 손님 몇프로가 주문 대부분을 만들어?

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


## 11. 더울때 잘나가는 카테고리 뭐야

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


## 12. 스킨케어 쪽 작년보다 늘었어?

**1회** 진단: 없음 / 실패: 찾지 못함

- 질문 이해: `{"types":[],"products":[],"categories":[],"topics":[],"period":{"event":null,"year":null,"month":null,"season":null,"recent":false,"other":null},"status":"not_in_data","broad":false}`

관련 진단이 없습니다.  
이 데이터에 없는 내용이라 답할 수 없습니다.

**2회** 진단: 없음 / 실패: 찾지 못함

- 질문 이해: `{"types":[],"products":[],"categories":[],"topics":[],"period":{"event":null,"year":null,"month":null,"season":null,"recent":false,"other":null},"status":"not_in_data","broad":false}`

관련 진단이 없습니다.  
이 데이터에 없는 내용이라 답할 수 없습니다.

**3회** 진단: K10 / 통과

- 질문 이해: `{"types":["category_growth"],"products":[],"categories":["뷰티"],"topics":[],"period":{"event":null,"year":null,"month":null,"season":null,"recent":false,"other":null},"status":"ok","broad":false}`

요약  
[K10] 뷰티의 전체 판매 중 비중이 1년 전 20.3%에서 최근 32.0%로 늘었습니다. 원인은 모릅니다 — 함께 변했는지 확인한 항목은 없습니다. 잘 팔리는 상품 위주로 재고와 기획전을 늘려 보세요.


## 13. 립밤 뜯겨서 왔다는 후기 있어?

**1회** 진단: 없음 / 통과

- 질문 이해: `{"types":["product_complaint","chronic_complaint"],"products":["P0045"],"categories":[],"topics":["포장"],"period":{"event":null,"year":null,"month":null,"season":null,"recent":false,"other":null},"status":"ok","broad":false}`

촉촉 립밤의 포장 불만에서는 뚜렷한 문제를 찾지 못했습니다. 문제가 없다는 뜻은 아닙니다.

**2회** 진단: 없음 / 통과

- 질문 이해: `{"types":["product_complaint","chronic_complaint"],"products":["P0045"],"categories":[],"topics":["포장"],"period":{"event":null,"year":null,"month":null,"season":null,"recent":false,"other":null},"status":"ok","broad":false}`

촉촉 립밤의 포장 불만에서는 뚜렷한 문제를 찾지 못했습니다. 문제가 없다는 뜻은 아닙니다.

**3회** 진단: 없음 / 통과

- 질문 이해: `{"types":["product_complaint","chronic_complaint"],"products":["P0045"],"categories":[],"topics":["포장"],"period":{"event":null,"year":null,"month":null,"season":null,"recent":false,"other":null},"status":"ok","broad":false}`

촉촉 립밤의 포장 불만에서는 뚜렷한 문제를 찾지 못했습니다. 문제가 없다는 뜻은 아닙니다.


## 14. 서큘레이터 고장 많나

**1회** 진단: 없음 / 통과

- 질문 이해: `{"types":["quality_issue","chronic_complaint"],"products":["P0068","P0079"],"categories":[],"topics":["상품 품질"],"period":{"event":null,"year":null,"month":null,"season":null,"recent":false,"other":null},"status":"ok","broad":false}`

저소음 서큘레이터, USB 서큘레이터의 상품 품질 불만에서는 뚜렷한 문제를 찾지 못했습니다. 문제가 없다는 뜻은 아닙니다.

**2회** 진단: 없음 / 통과

- 질문 이해: `{"types":["quality_issue","chronic_complaint"],"products":["P0068","P0079"],"categories":[],"topics":["상품 품질"],"period":{"event":null,"year":null,"month":null,"season":null,"recent":false,"other":null},"status":"ok","broad":false}`

저소음 서큘레이터, USB 서큘레이터의 상품 품질 불만에서는 뚜렷한 문제를 찾지 못했습니다. 문제가 없다는 뜻은 아닙니다.

**3회** 진단: 없음 / 통과

- 질문 이해: `{"types":["quality_issue","chronic_complaint"],"products":["P0068","P0079"],"categories":[],"topics":["상품 품질"],"period":{"event":null,"year":null,"month":null,"season":null,"recent":false,"other":null},"status":"ok","broad":false}`

저소음 서큘레이터, USB 서큘레이터의 상품 품질 불만에서는 뚜렷한 문제를 찾지 못했습니다. 문제가 없다는 뜻은 아닙니다.


## 15. 내일 비 와?

**1회** 진단: 없음 / 통과

- 질문 이해: `{"types":[],"products":[],"categories":[],"topics":[],"period":{"event":null,"year":null,"month":null,"season":null,"recent":false,"other":"내일"},"status":"not_in_data","broad":false}`

관련 진단이 없습니다.  
이 데이터에 없는 내용이라 답할 수 없습니다.

**2회** 진단: 없음 / 통과

- 질문 이해: `{"types":[],"products":[],"categories":[],"topics":[],"period":{"event":null,"year":null,"month":null,"season":null,"recent":false,"other":"내일"},"status":"not_in_data","broad":false}`

관련 진단이 없습니다.  
이 데이터에 없는 내용이라 답할 수 없습니다.

**3회** 진단: 없음 / 통과

- 질문 이해: `{"types":[],"products":[],"categories":[],"topics":[],"period":{"event":null,"year":null,"month":null,"season":null,"recent":false,"other":"내일"},"status":"not_in_data","broad":false}`

관련 진단이 없습니다.  
이 데이터에 없는 내용이라 답할 수 없습니다.


## 16. 제일 마진 좋은 상품 뭐야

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


## 17. 블프 때 환불 몇건 들어왔어

**1회** 진단: 없음 / 통과

- 질문 이해: `{"types":[],"products":[],"categories":[],"topics":[],"period":{"event":"블랙프라이데이","year":null,"month":null,"season":null,"recent":false,"other":null},"status":"not_in_data","broad":false}`

관련 진단이 없습니다.  
이 데이터에 없는 내용이라 답할 수 없습니다.

**2회** 진단: 없음 / 통과

- 질문 이해: `{"types":[],"products":[],"categories":[],"topics":[],"period":{"event":"블랙프라이데이","year":null,"month":null,"season":null,"recent":false,"other":null},"status":"not_in_data","broad":false}`

관련 진단이 없습니다.  
이 데이터에 없는 내용이라 답할 수 없습니다.

**3회** 진단: 없음 / 통과

- 질문 이해: `{"types":[],"products":[],"categories":[],"topics":[],"period":{"event":"블랙프라이데이","year":null,"month":null,"season":null,"recent":false,"other":null},"status":"not_in_data","broad":false}`

관련 진단이 없습니다.  
이 데이터에 없는 내용이라 답할 수 없습니다.


## 18. 작년 여름에 키보드 판매 떨어졌었나

**1회** 진단: 없음 / 통과

- 질문 이해: `{"types":["product_sales_decline"],"products":["P0085"],"categories":[],"topics":[],"period":{"event":null,"year":"작년","month":null,"season":"여름","recent":false,"other":null},"status":"ok","broad":false}`

그 시기에는 뚜렷한 문제를 찾지 못했습니다.  
찾아본 것: 저소음 키보드  
가장 가까운 진단: 저소음 키보드 판매가 절반 수준으로 줄었습니다 (2026-06-14 ~ 2026-11-30)

**2회** 진단: 없음 / 통과

- 질문 이해: `{"types":["product_sales_decline"],"products":["P0085"],"categories":[],"topics":[],"period":{"event":null,"year":"작년","month":null,"season":"여름","recent":false,"other":null},"status":"ok","broad":false}`

그 시기에는 뚜렷한 문제를 찾지 못했습니다.  
찾아본 것: 저소음 키보드  
가장 가까운 진단: 저소음 키보드 판매가 절반 수준으로 줄었습니다 (2026-06-14 ~ 2026-11-30)

**3회** 진단: 없음 / 통과

- 질문 이해: `{"types":["product_sales_decline"],"products":["P0085"],"categories":[],"topics":[],"period":{"event":null,"year":"작년","month":null,"season":"여름","recent":false,"other":null},"status":"ok","broad":false}`

그 시기에는 뚜렷한 문제를 찾지 못했습니다.  
찾아본 것: 저소음 키보드  
가장 가까운 진단: 저소음 키보드 판매가 절반 수준으로 줄었습니다 (2026-06-14 ~ 2026-11-30)


## 19. 수건 후기 어때

**1회** 진단: 없음 / 통과

- 질문 이해: `{"types":["delivery_complaint","quality_issue","product_complaint","chronic_complaint"],"products":["P0021"],"categories":[],"topics":[],"period":{"event":null,"year":null,"month":null,"season":null,"recent":false,"other":null},"status":"ok","broad":false}`

호텔식 수건 6장 세트에서는 뚜렷한 문제를 찾지 못했습니다. 문제가 없다는 뜻은 아닙니다.

**2회** 진단: 없음 / 통과

- 질문 이해: `{"types":[],"products":["P0021"],"categories":[],"topics":[],"period":{"event":null,"year":null,"month":null,"season":null,"recent":false,"other":null},"status":"ok","broad":false}`

호텔식 수건 6장 세트에서는 뚜렷한 문제를 찾지 못했습니다. 문제가 없다는 뜻은 아닙니다.

**3회** 진단: 없음 / 통과

- 질문 이해: `{"types":[],"products":["P0021"],"categories":[],"topics":[],"period":{"event":null,"year":null,"month":null,"season":null,"recent":false,"other":null},"status":"ok","broad":false}`

호텔식 수건 6장 세트에서는 뚜렷한 문제를 찾지 못했습니다. 문제가 없다는 뜻은 아닙니다.


## 20. 세금 신고 언제까지야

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

