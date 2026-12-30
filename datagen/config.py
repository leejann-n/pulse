"""데이터셋 설정. 기간, 규모, 비율은 모두 여기서 바꾼다. (가상 데이터)"""
from datetime import date

SEED = 20261229
SERVICE_NAME = "PULSE"
SHOP_NAME = "모퉁이상점"  # 가상의 쇼핑몰

# 날짜를 고정해야 언제 실행해도 같은 데이터가 나온다. 계절성을 보려면 두 해가 필요하다.
START = date(2024, 12, 1)
END = date(2026, 11, 30)
DAYS = (END - START).days + 1

N_CUSTOMERS = 6_000
N_ORDERS = 24_000
N_SESSIONS = 600_000
N_REVIEWS = 8_000

# 상품 ID는 카테고리 순서대로 20개씩: P0001~P0020 패션의류, P0021~P0040 홈리빙 ...
CATEGORIES = ["패션의류", "홈리빙", "뷰티", "여름가전", "디지털액세서리"]
PER_CATEGORY = 20
# 시나리오와 대조군 상품은 표본이 충분하도록 카테고리 판매의 20%를 차지하게 한다.
TARGET_SHARE_IN_CATEGORY = 0.20

# 채널별 (방문 비중, 상대 전환력)
CHANNELS = {"검색": (0.33, 1.0), "SNS광고": (0.30, 0.4), "직접방문": (0.20, 1.2),
            "제휴": (0.10, 0.7), "이메일": (0.07, 1.3)}
REGIONS = {"서울": .22, "경기": .27, "인천": .06, "부산": .07, "대구": .05, "대전": .03, "광주": .03,
           "울산": .02, "세종": .01, "강원": .03, "충북": .03, "충남": .04, "전북": .03, "전남": .03,
           "경북": .04, "경남": .03, "제주": .01}

FREE_SHIPPING_OVER = 50_000
SHIPPING_FEE = 3_000

# raw/에 넣을 오류: (테이블, 컬럼, 해당 테이블 행 대비 비율)
ISSUES = [
    ("missing_value", "customers", "region", 0.01),
    ("missing_value", "orders", "payment_method", 0.005),
    ("missing_value", "reviews", "review_text", 0.005),
    ("duplicate_row", "orders", None, 0.003),
    ("duplicate_row", "reviews", None, 0.005),
    ("invalid_price", "order_items", "unit_price", 0.002),
    ("invalid_quantity", "order_items", "quantity", 0.002),
    ("bad_date_format", "orders", "order_date", 0.003),
    ("bad_date_format", "reviews", "review_date", 0.003),
    ("broken_reference", "order_items", "product_id", 0.001),
    ("broken_reference", "reviews", "order_id", 0.002),
]
