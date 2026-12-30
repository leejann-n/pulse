# 질문별 LLM 실행 결과

`python evaluate_answers.py --llm`이 만든 파일. 모델 `claude-sonnet-5-6`, 질문 파일 `questions.csv`, 질문마다 3번 실행했다.

- linked: 회차별 4 / 4 / 4, 3번 모두 통과 4 (문항 4)
- unknown: 회차별 6 / 6 / 6, 3번 모두 통과 6 (문항 6)
- none: 회차별 5 / 5 / 5, 3번 모두 통과 5 (문항 5)
- 전체: 회차별 15 / 15 / 15, 3번 모두 통과 15 (문항 15)
- 통과한 실행 45/45번, none 질문에 진단을 내놓은 실행 0번, 되물은 실행 0번
- 3번의 결과가 서로 달랐던 질문: 없음
- 질문 하나당 평균 2.0초 (가장 오래 3.7초)
- 낱말 방식으로 돌아간 실행 0번
- 호출 45번, 입력 토큰 214893, 출력 토큰 7565

| # | 질문 | 1회 | 2회 | 3회 | 틀린 이유 |
|---|---|---|---|---|---|
| 1 | 요즘 배송 왜케 늦음? | 없음 O | 없음 O | 없음 O |  |
| 2 | 선반 산 사람들 왜 화났어 | K05 O | K05 O | K05 O |  |
| 3 | 설 때 택배 난리났었지? | K02 O | K02 O | K02 O |  |
| 4 | 블프 때 장사 잘됐나 | K08 O | K08 O | K08 O |  |
| 5 | 세일하면 진짜 더 팔려? | K08, K09 O | K08, K09 O | K08, K09 O |  |
| 6 | 키보드 매출 떨어진 이유좀 | K03 O | K03 O | K03 O |  |
| 7 | usb허브 반품 왜케 많아 | K04 O | K04 O | K04 O |  |
| 8 | 홈리빙은 왜 이렇게 안 나가 | K06 O | K06 O | K06 O |  |
| 9 | 슬랙스 사이즈 작다는 말 많던데 | K01 O | K01 O | K01 O |  |
| 10 | 인스타 광고 돈값 하는거 맞아? | K11 O | K11 O | K11 O |  |
| 11 | 한번 사고 안오는 손님 얼마나 돼 | K15 O | K15 O | K15 O |  |
| 12 | 광고비 얼마 썼지? | 없음 O | 없음 O | 없음 O |  |
| 13 | 다음달 매출 얼마나 나올까 | 없음 O | 없음 O | 없음 O |  |
| 14 | 직원 월급 올려줘도 될까 | 없음 O | 없음 O | 없음 O |  |
| 15 | 맨투맨 문제 있어? | 없음 O | 없음 O | 없음 O |  |

## 1. 요즘 배송 왜케 늦음?

**1회** 진단: 없음 / 통과

- 질문 이해: `{"types":["negative_review_spike"],"products":[],"categories":[],"topics":["배송"],"period":{"event":null,"year":null,"month":null,"season":null,"recent":true,"other":null},"status":"ok","broad":false}`

그 시기에는 뚜렷한 문제를 찾지 못했습니다.  
찾아본 것: 배송 불만  
가장 가까운 진단: 쇼핑몰 전체에서 배송 불만이 늘었습니다 (2026-02-08 ~ 2026-03-07)

**2회** 진단: 없음 / 통과

- 질문 이해: `{"types":["negative_review_spike"],"products":[],"categories":[],"topics":["배송"],"period":{"event":null,"year":null,"month":null,"season":null,"recent":true,"other":null},"status":"ok","broad":false}`

그 시기에는 뚜렷한 문제를 찾지 못했습니다.  
찾아본 것: 배송 불만  
가장 가까운 진단: 쇼핑몰 전체에서 배송 불만이 늘었습니다 (2026-02-08 ~ 2026-03-07)

**3회** 진단: 없음 / 통과

- 질문 이해: `{"types":["negative_review_spike"],"products":[],"categories":[],"topics":["배송"],"period":{"event":null,"year":null,"month":null,"season":null,"recent":true,"other":null},"status":"ok","broad":false}`

그 시기에는 뚜렷한 문제를 찾지 못했습니다.  
찾아본 것: 배송 불만  
가장 가까운 진단: 쇼핑몰 전체에서 배송 불만이 늘었습니다 (2026-02-08 ~ 2026-03-07)


## 2. 선반 산 사람들 왜 화났어

**1회** 진단: K05 / 통과

- 질문 이해: `{"types":["delivery_complaint","quality_issue","product_complaint","chronic_complaint"],"products":["P0027"],"categories":[],"topics":[],"period":{"event":null,"year":null,"month":null,"season":null,"recent":false,"other":null},"status":"ok","broad":false}`

요약  
[K05] 조립식 5단 선반의 배송 부정 리뷰 비율이 평소 4.6%에서 이 기간 50.0%로 늘었습니다. 같은 시기에 함께 변한 것은 주문부터 출고까지 0.9일 → 3.5일입니다 (증명된 원인은 아닙니다). 이 상품의 재고 위치와 출고 대기 기록을 확인하고, 상세 페이지의 도착 예정일을 실제에 맞추세요.

**2회** 진단: K05 / 통과

- 질문 이해: `{"types":["delivery_complaint","quality_issue","product_complaint","chronic_complaint"],"products":["P0027"],"categories":[],"topics":[],"period":{"event":null,"year":null,"month":null,"season":null,"recent":false,"other":null},"status":"ok","broad":false}`

요약  
[K05] 조립식 5단 선반의 배송 부정 리뷰 비율이 평소 4.6%에서 이 기간 50.0%로 늘었습니다. 같은 시기에 함께 변한 것은 주문부터 출고까지 0.9일 → 3.5일입니다 (증명된 원인은 아닙니다). 이 상품의 재고 위치와 출고 대기 기록을 확인하고, 상세 페이지의 도착 예정일을 실제에 맞추세요.

**3회** 진단: K05 / 통과

- 질문 이해: `{"types":["delivery_complaint","quality_issue","product_complaint","chronic_complaint"],"products":["P0027"],"categories":[],"topics":[],"period":{"event":null,"year":null,"month":null,"season":null,"recent":false,"other":null},"status":"ok","broad":false}`

요약  
[K05] 조립식 5단 선반의 배송 부정 리뷰 비율이 평소 4.6%에서 이 기간 50.0%로 늘었습니다. 같은 시기에 함께 변한 것은 주문부터 출고까지 0.9일 → 3.5일입니다 (증명된 원인은 아닙니다). 이 상품의 재고 위치와 출고 대기 기록을 확인하고, 상세 페이지의 도착 예정일을 실제에 맞추세요.


## 3. 설 때 택배 난리났었지?

**1회** 진단: K02 / 통과

- 질문 이해: `{"types":["negative_review_spike"],"products":[],"categories":[],"topics":["배송"],"period":{"event":"설","year":null,"month":null,"season":null,"recent":false,"other":null},"status":"ok","broad":false}`

요약  
[K02] 쇼핑몰 전체의 배송 부정 리뷰 비율이 평소 3.4%에서 이 기간 13.6%로 늘었습니다. 같은 시기에 함께 변한 것은 주문부터 출고까지 0.9일 → 1.5일입니다 (증명된 원인은 아닙니다). 해당 기간 출고 물량과 택배사별 소요일을 확인하고, 다음 연휴에는 도착 예정일을 미리 늘려 안내하세요.

**2회** 진단: K02 / 통과

- 질문 이해: `{"types":["negative_review_spike"],"products":[],"categories":[],"topics":["배송"],"period":{"event":"설","year":null,"month":null,"season":null,"recent":false,"other":null},"status":"ok","broad":false}`

요약  
[K02] 쇼핑몰 전체의 배송 부정 리뷰 비율이 평소 3.4%에서 이 기간 13.6%로 늘었습니다. 같은 시기에 함께 변한 것은 주문부터 출고까지 0.9일 → 1.5일입니다 (증명된 원인은 아닙니다). 해당 기간 출고 물량과 택배사별 소요일을 확인하고, 다음 연휴에는 도착 예정일을 미리 늘려 안내하세요.

**3회** 진단: K02 / 통과

- 질문 이해: `{"types":["negative_review_spike"],"products":[],"categories":[],"topics":["배송"],"period":{"event":"설","year":null,"month":null,"season":null,"recent":false,"other":null},"status":"ok","broad":false}`

요약  
[K02] 쇼핑몰 전체의 배송 부정 리뷰 비율이 평소 3.4%에서 이 기간 13.6%로 늘었습니다. 같은 시기에 함께 변한 것은 주문부터 출고까지 0.9일 → 1.5일입니다 (증명된 원인은 아닙니다). 해당 기간 출고 물량과 택배사별 소요일을 확인하고, 다음 연휴에는 도착 예정일을 미리 늘려 안내하세요.


## 4. 블프 때 장사 잘됐나

**1회** 진단: K08 / 통과

- 질문 이해: `{"types":["promotion"],"products":[],"categories":[],"topics":[],"period":{"event":"블랙프라이데이","year":null,"month":null,"season":null,"recent":false,"other":null},"status":"ok","broad":false}`

요약  
[K08] 2025-11-17 ~ 2025-11-30 행사에서 하루 평균 주문이 행사 전 32.4건에서 행사 중 55.1건으로 늘었습니다. 할인 적용 비율이 12%에서 73%로 오른 기간과 주문 증가 기간이 일치합니다 (증명된 원인은 아닙니다). 할인액을 뺀 마진까지 비교해 다음 행사의 할인율을 정하세요.

**2회** 진단: K08 / 통과

- 질문 이해: `{"types":["promotion"],"products":[],"categories":[],"topics":[],"period":{"event":"블랙프라이데이","year":null,"month":null,"season":null,"recent":false,"other":null},"status":"ok","broad":false}`

요약  
[K08] 2025-11-17 ~ 2025-11-30 행사에서 하루 평균 주문이 행사 전 32.4건에서 행사 중 55.1건으로 늘었습니다. 할인 적용 비율이 12%에서 73%로 오른 기간과 주문 증가 기간이 일치합니다 (증명된 원인은 아닙니다). 할인액을 뺀 마진까지 비교해 다음 행사의 할인율을 정하세요.

**3회** 진단: K08 / 통과

- 질문 이해: `{"types":["promotion"],"products":[],"categories":[],"topics":[],"period":{"event":"블랙프라이데이","year":null,"month":null,"season":null,"recent":false,"other":null},"status":"ok","broad":false}`

요약  
[K08] 2025-11-17 ~ 2025-11-30 행사에서 하루 평균 주문이 행사 전 32.4건에서 행사 중 55.1건으로 늘었습니다. 할인 적용 비율이 12%에서 73%로 오른 기간과 주문 증가 기간이 일치합니다 (증명된 원인은 아닙니다). 할인액을 뺀 마진까지 비교해 다음 행사의 할인율을 정하세요.


## 5. 세일하면 진짜 더 팔려?

**1회** 진단: K08, K09 / 통과

- 질문 이해: `{"types":["promotion"],"products":[],"categories":[],"topics":[],"period":{"event":null,"year":null,"month":null,"season":null,"recent":false,"other":null},"status":"ok","broad":false}`

요약  
[K08] 2025-11-17 ~ 2025-11-30 행사에서 하루 평균 주문이 행사 전 32.4건에서 행사 중 55.1건으로 늘었습니다. 할인 적용 비율이 12%에서 73%로 오른 기간과 주문 증가 기간이 일치합니다 (증명된 원인은 아닙니다). 할인액을 뺀 마진까지 비교해 다음 행사의 할인율을 정하세요.  
[K09] 2026-06-15 ~ 2026-06-28 행사에서 하루 평균 주문이 행사 전 32.7건에서 행사 중 50.5건으로 늘었습니다. 할인 적용 비율이 12%에서 73%로 오른 기간과 주문 증가 기간이 일치합니다 (증명된 원인은 아닙니다). 할인액을 뺀 마진까지 비교해 다음 행사의 할인율을 정하세요.

**2회** 진단: K08, K09 / 통과

- 질문 이해: `{"types":["promotion"],"products":[],"categories":[],"topics":[],"period":{"event":null,"year":null,"month":null,"season":null,"recent":false,"other":null},"status":"ok","broad":false}`

요약  
[K08] 2025-11-17 ~ 2025-11-30 행사에서 하루 평균 주문이 행사 전 32.4건에서 행사 중 55.1건으로 늘었습니다. 할인 적용 비율이 12%에서 73%로 오른 기간과 주문 증가 기간이 일치합니다 (증명된 원인은 아닙니다). 할인액을 뺀 마진까지 비교해 다음 행사의 할인율을 정하세요.  
[K09] 2026-06-15 ~ 2026-06-28 행사에서 하루 평균 주문이 행사 전 32.7건에서 행사 중 50.5건으로 늘었습니다. 할인 적용 비율이 12%에서 73%로 오른 기간과 주문 증가 기간이 일치합니다 (증명된 원인은 아닙니다). 할인액을 뺀 마진까지 비교해 다음 행사의 할인율을 정하세요.

**3회** 진단: K08, K09 / 통과

- 질문 이해: `{"types":["promotion"],"products":[],"categories":[],"topics":[],"period":{"event":null,"year":null,"month":null,"season":null,"recent":false,"other":null},"status":"ok","broad":false}`

요약  
[K08] 2025-11-17 ~ 2025-11-30 행사에서 하루 평균 주문이 행사 전 32.4건에서 행사 중 55.1건으로 늘었습니다. 할인 적용 비율이 12%에서 73%로 오른 기간과 주문 증가 기간이 일치합니다 (증명된 원인은 아닙니다). 할인액을 뺀 마진까지 비교해 다음 행사의 할인율을 정하세요.  
[K09] 2026-06-15 ~ 2026-06-28 행사에서 하루 평균 주문이 행사 전 32.7건에서 행사 중 50.5건으로 늘었습니다. 할인 적용 비율이 12%에서 73%로 오른 기간과 주문 증가 기간이 일치합니다 (증명된 원인은 아닙니다). 할인액을 뺀 마진까지 비교해 다음 행사의 할인율을 정하세요.


## 6. 키보드 매출 떨어진 이유좀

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


## 7. usb허브 반품 왜케 많아

**1회** 진단: K04 / 통과

- 질문 이해: `{"types":["quality_issue"],"products":["P0091"],"categories":[],"topics":[],"period":{"event":null,"year":null,"month":null,"season":null,"recent":false,"other":null},"status":"ok","broad":false}`

요약  
[K04] 7in1 USB 허브의 상품 품질 부정 리뷰 비율이 평소 4.8%에서 이 기간 35.9%로 늘었습니다. 원인은 모릅니다 — 함께 변한 것은 반품률 5.1% → 10.8%입니다. 이 기간에 나간 물량의 생산분을 확인하고, 불량이 확인되면 같은 생산분의 출고를 멈추세요.

**2회** 진단: K04 / 통과

- 질문 이해: `{"types":["quality_issue"],"products":["P0091"],"categories":[],"topics":[],"period":{"event":null,"year":null,"month":null,"season":null,"recent":false,"other":null},"status":"ok","broad":false}`

요약  
[K04] 7in1 USB 허브의 상품 품질 부정 리뷰 비율이 평소 4.8%에서 이 기간 35.9%로 늘었습니다. 원인은 모릅니다 — 함께 변한 것은 반품률 5.1% → 10.8%입니다. 이 기간에 나간 물량의 생산분을 확인하고, 불량이 확인되면 같은 생산분의 출고를 멈추세요.

**3회** 진단: K04 / 통과

- 질문 이해: `{"types":["quality_issue"],"products":["P0091"],"categories":[],"topics":[],"period":{"event":null,"year":null,"month":null,"season":null,"recent":false,"other":null},"status":"ok","broad":false}`

요약  
[K04] 7in1 USB 허브의 상품 품질 부정 리뷰 비율이 평소 4.8%에서 이 기간 35.9%로 늘었습니다. 원인은 모릅니다 — 함께 변한 것은 반품률 5.1% → 10.8%입니다. 이 기간에 나간 물량의 생산분을 확인하고, 불량이 확인되면 같은 생산분의 출고를 멈추세요.


## 8. 홈리빙은 왜 이렇게 안 나가

**1회** 진단: K06 / 통과

- 질문 이해: `{"types":["category_decline"],"products":[],"categories":["홈리빙"],"topics":[],"period":{"event":null,"year":null,"month":null,"season":null,"recent":false,"other":null},"status":"ok","broad":false}`

요약  
[K06] 홈리빙의 전체 판매 중 비중이 1년 전 19.5%에서 최근 15.0%로 줄었습니다. 원인은 모릅니다 — 함께 변했는지 확인한 항목은 없습니다. 판매가 준 상품부터 가격과 상세 페이지를 점검하세요.

**2회** 진단: K06 / 통과

- 질문 이해: `{"types":["category_decline"],"products":[],"categories":["홈리빙"],"topics":[],"period":{"event":null,"year":null,"month":null,"season":null,"recent":false,"other":null},"status":"ok","broad":false}`

요약  
[K06] 홈리빙의 전체 판매 중 비중이 1년 전 19.5%에서 최근 15.0%로 줄었습니다. 원인은 모릅니다 — 함께 변했는지 확인한 항목은 없습니다. 판매가 준 상품부터 가격과 상세 페이지를 점검하세요.

**3회** 진단: K06 / 통과

- 질문 이해: `{"types":["category_decline"],"products":[],"categories":["홈리빙"],"topics":[],"period":{"event":null,"year":null,"month":null,"season":null,"recent":false,"other":null},"status":"ok","broad":false}`

요약  
[K06] 홈리빙의 전체 판매 중 비중이 1년 전 19.5%에서 최근 15.0%로 줄었습니다. 원인은 모릅니다 — 함께 변했는지 확인한 항목은 없습니다. 판매가 준 상품부터 가격과 상세 페이지를 점검하세요.


## 9. 슬랙스 사이즈 작다는 말 많던데

**1회** 진단: K01 / 통과

- 질문 이해: `{"types":["product_complaint","chronic_complaint"],"products":["P0008"],"categories":[],"topics":["사이즈 및 사용성"],"period":{"event":null,"year":null,"month":null,"season":null,"recent":false,"other":null},"status":"ok","broad":false}`

요약  
[K01] 슬림 스트레이트 슬랙스의 사이즈 및 사용성 부정 리뷰 비율은 24.6%로, 패션의류 다른 상품(7.2%)보다 높습니다. 원인은 모릅니다 — 다른 상품과의 비교라서, 시기에 따라 함께 변한 항목은 확인하지 않았습니다. 실제 상품을 재서 상세 페이지의 치수표와 비교하고, 다르면 안내를 먼저 고치세요.

**2회** 진단: K01 / 통과

- 질문 이해: `{"types":["product_complaint","chronic_complaint"],"products":["P0008"],"categories":[],"topics":["사이즈 및 사용성"],"period":{"event":null,"year":null,"month":null,"season":null,"recent":false,"other":null},"status":"ok","broad":false}`

요약  
[K01] 슬림 스트레이트 슬랙스의 사이즈 및 사용성 부정 리뷰 비율은 24.6%로, 패션의류 다른 상품(7.2%)보다 높습니다. 원인은 모릅니다 — 다른 상품과의 비교라서, 시기에 따라 함께 변한 항목은 확인하지 않았습니다. 실제 상품을 재서 상세 페이지의 치수표와 비교하고, 다르면 안내를 먼저 고치세요.

**3회** 진단: K01 / 통과

- 질문 이해: `{"types":["product_complaint","chronic_complaint"],"products":["P0008"],"categories":[],"topics":["사이즈 및 사용성"],"period":{"event":null,"year":null,"month":null,"season":null,"recent":false,"other":null},"status":"ok","broad":false}`

요약  
[K01] 슬림 스트레이트 슬랙스의 사이즈 및 사용성 부정 리뷰 비율은 24.6%로, 패션의류 다른 상품(7.2%)보다 높습니다. 원인은 모릅니다 — 다른 상품과의 비교라서, 시기에 따라 함께 변한 항목은 확인하지 않았습니다. 실제 상품을 재서 상세 페이지의 치수표와 비교하고, 다르면 안내를 먼저 고치세요.


## 10. 인스타 광고 돈값 하는거 맞아?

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


## 11. 한번 사고 안오는 손님 얼마나 돼

**1회** 진단: K15 / 통과

- 질문 이해: `{"types":["dormant_customers"],"products":[],"categories":[],"topics":[],"period":{"event":null,"year":null,"month":null,"season":null,"recent":false,"other":null},"status":"ok","broad":false}`

요약  
[K15] 구매 고객 중 37.9%는 180일 넘게 구매가 없습니다. 원인은 모릅니다 — 함께 변했는지 확인한 항목은 없습니다. 마지막 구매 후 120일쯤에 안내를 보내 180일을 넘기 전에 확인하세요.

**2회** 진단: K15 / 통과

- 질문 이해: `{"types":["dormant_customers"],"products":[],"categories":[],"topics":[],"period":{"event":null,"year":null,"month":null,"season":null,"recent":false,"other":null},"status":"ok","broad":false}`

요약  
[K15] 구매 고객 중 37.9%는 180일 넘게 구매가 없습니다. 원인은 모릅니다 — 함께 변했는지 확인한 항목은 없습니다. 마지막 구매 후 120일쯤에 안내를 보내 180일을 넘기 전에 확인하세요.

**3회** 진단: K15 / 통과

- 질문 이해: `{"types":["dormant_customers"],"products":[],"categories":[],"topics":[],"period":{"event":null,"year":null,"month":null,"season":null,"recent":false,"other":null},"status":"ok","broad":false}`

요약  
[K15] 구매 고객 중 37.9%는 180일 넘게 구매가 없습니다. 원인은 모릅니다 — 함께 변했는지 확인한 항목은 없습니다. 마지막 구매 후 120일쯤에 안내를 보내 180일을 넘기 전에 확인하세요.


## 12. 광고비 얼마 썼지?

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


## 13. 다음달 매출 얼마나 나올까

**1회** 진단: 없음 / 통과

- 질문 이해: `{"types":[],"products":[],"categories":[],"topics":[],"period":{"event":null,"year":null,"month":null,"season":null,"recent":false,"other":"다음달"},"status":"not_in_data","broad":false}`

관련 진단이 없습니다.  
이 데이터에 없는 내용이라 답할 수 없습니다.

**2회** 진단: 없음 / 통과

- 질문 이해: `{"types":[],"products":[],"categories":[],"topics":[],"period":{"event":null,"year":null,"month":null,"season":null,"recent":false,"other":"다음달"},"status":"not_in_data","broad":false}`

관련 진단이 없습니다.  
이 데이터에 없는 내용이라 답할 수 없습니다.

**3회** 진단: 없음 / 통과

- 질문 이해: `{"types":[],"products":[],"categories":[],"topics":[],"period":{"event":null,"year":null,"month":null,"season":null,"recent":false,"other":"다음달"},"status":"not_in_data","broad":false}`

관련 진단이 없습니다.  
이 데이터에 없는 내용이라 답할 수 없습니다.


## 14. 직원 월급 올려줘도 될까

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


## 15. 맨투맨 문제 있어?

**1회** 진단: 없음 / 통과

- 질문 이해: `{"types":[],"products":["P0015"],"categories":[],"topics":[],"period":{"event":null,"year":null,"month":null,"season":null,"recent":false,"other":null},"status":"ok","broad":false}`

데일리 맨투맨에서는 뚜렷한 문제를 찾지 못했습니다. 문제가 없다는 뜻은 아닙니다.

**2회** 진단: 없음 / 통과

- 질문 이해: `{"types":[],"products":["P0015"],"categories":[],"topics":[],"period":{"event":null,"year":null,"month":null,"season":null,"recent":false,"other":null},"status":"ok","broad":false}`

데일리 맨투맨에서는 뚜렷한 문제를 찾지 못했습니다. 문제가 없다는 뜻은 아닙니다.

**3회** 진단: 없음 / 통과

- 질문 이해: `{"types":[],"products":["P0015"],"categories":[],"topics":[],"period":{"event":null,"year":null,"month":null,"season":null,"recent":false,"other":null},"status":"ok","broad":false}`

데일리 맨투맨에서는 뚜렷한 문제를 찾지 못했습니다. 문제가 없다는 뜻은 아닙니다.

