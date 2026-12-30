"""테이블 정의. 타입은 PostgreSQL 기준이다.

TABLES: {테이블: {컬럼: (타입, NULL 허용)}}. 첫 번째 컬럼이 PK다.
처음 기획에 없던 컬럼에는 [추가]를 붙였다.
"""

TABLES = {
    "customers": {
        "customer_id": ("text", False),          # C00001
        "gender": ("text", True),
        "age_group": ("text", True),
        "signup_date": ("date", False),
        "region": ("text", False),
        "acquisition_channel": ("text", False),  # 최초 유입 경로
    },
    "products": {
        "product_id": ("text", False),           # P0001
        "product_name": ("text", False),
        "category": ("text", False),
        "brand": ("text", False),
        "price": ("integer", False),             # 현재 판매가, 원
        "cost": ("integer", False),
        "launch_date": ("date", False),
        "status": ("text", False),
    },
    "orders": {
        "order_id": ("text", False),             # O000001
        "customer_id": ("text", False),
        "order_date": ("date", False),
        "order_status": ("text", False),
        "payment_method": ("text", False),
        "shipping_region": ("text", False),
        "shipped_date": ("date", True),          # [추가] 배송 지연 분석용
        "delivered_date": ("date", True),        # [추가]
        "shipping_fee": ("integer", False),      # [추가]
        "total_amount": ("integer", False),      # [추가] 금액 일관성 검증용
    },
    "order_items": {
        "order_item_id": ("text", False),        # I000001
        "order_id": ("text", False),
        "product_id": ("text", False),
        "quantity": ("integer", False),
        "unit_price": ("integer", False),        # 구매 당시 단가
        "discount": ("integer", False),          # 이 줄 전체의 할인액
    },
    "website_sessions": {
        "session_id": ("text", False),           # S0000001
        "customer_id": ("text", True),           # 비회원은 NULL
        "session_date": ("date", False),
        "device_type": ("text", False),
        "acquisition_channel": ("text", False),  # 이번 방문의 유입 경로
        "viewed_product": ("boolean", False),
        "added_to_cart": ("boolean", False),
        "started_checkout": ("boolean", False),
        "completed_purchase": ("boolean", False),
        "order_id": ("text", True),              # [추가] 구매 완료 세션만 값이 있음
    },
    "reviews": {
        "review_id": ("text", False),            # R00001
        "customer_id": ("text", False),
        "product_id": ("text", False),
        "order_id": ("text", False),
        "review_date": ("date", False),
        "rating": ("smallint", False),
        "review_text": ("text", False),
    },
}

# 리뷰 정답 라벨: data/ground_truth/review_labels.csv
REVIEW_LABELS = {
    "review_id": ("text", False),
    "sentiment_label": ("text", False),
    "topic_label": ("text", False),
    "secondary_topic": ("text", True),
    "has_complaint": ("boolean", False),        # 칭찬 글이라도 불만이 섞였으면 참
    "eval_fold": ("smallint", False),          # 0~4. 같은 문구는 항상 같은 fold에만 있다
}

SENTIMENTS = ["positive", "neutral", "negative"]
TOPICS = ["배송", "상품 품질", "가격", "디자인", "사이즈 및 사용성", "고객 서비스", "포장", "기타"]

# (자식 테이블, 컬럼, 부모 테이블)
FOREIGN_KEYS = [
    ("orders", "customer_id", "customers"),
    ("order_items", "order_id", "orders"),
    ("order_items", "product_id", "products"),
    ("website_sessions", "customer_id", "customers"),
    ("website_sessions", "order_id", "orders"),
    ("reviews", "customer_id", "customers"),
    ("reviews", "product_id", "products"),
    ("reviews", "order_id", "orders"),
]
