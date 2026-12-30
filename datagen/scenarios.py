"""심어 둘 비즈니스 상황과 대조군. business_scenarios.json의 원본이다.

kind
  ratio      : 측정 구간 값 / 비교 구간 값 = expected
  rate       : 측정 구간의 비율 = expected (비교 구간은 baseline_value)
  structural : 특정 시점이 아니라 데이터 전체의 구조적 차이
  control    : 문제가 없어야 하는 대상 (문제로 보고하면 오탐)
tolerance는 표본 변동을 감안한 허용 오차다(ratio와 배수는 상대값, 비율은 절대값).
"""
from dataclasses import asdict, dataclass
from datetime import date as D
from typing import Optional

from .config import END, START


@dataclass(frozen=True)
class Scenario:
    scenario_id: str
    scenario_type: str
    kind: str
    metric: str
    expected_pattern: str
    severity: str
    observed: str                # 데이터에서 확인되는 사실
    hypothesis: str              # 설정한 원인 (사실이라는 뜻이 아님)
    cause_testable: bool         # 데이터만으로 원인을 뒷받침할 수 있는가
    expected: Optional[float] = None
    baseline_value: Optional[float] = None
    tolerance: Optional[float] = None
    target_product_id: Optional[str] = None
    target_category: Optional[str] = None
    start_date: D = START
    end_date: D = END
    baseline_start: Optional[D] = None
    baseline_end: Optional[D] = None

    def to_dict(self):
        return {k: v.isoformat() if isinstance(v, D) else v for k, v in asdict(self).items()}


SCENARIOS = [
    Scenario("S01", "product_sales_decline", "ratio", "카테고리 내 판매 수량 점유율",
             "6월부터 점유율이 절반으로 감소", "high",
             "P0085의 카테고리 내 점유율이 2026년 6월부터 절반 수준이다.",
             "경쟁 상품 출시", False, 0.5, None, 0.20, "P0085", None,
             D(2026, 6, 1), END, D(2025, 12, 1), D(2026, 5, 31)),
    Scenario("S02", "category_seasonality", "ratio", "전체 판매 수량 중 카테고리 비중",
             "여름(6~8월) 비중이 봄의 2배, 두 해 반복", "medium",
             "여름가전 비중이 두 해 모두 6~8월에 높다.",
             "더위로 인한 수요 증가", False, 2.0, None, 0.15, None, "여름가전",
             D(2026, 6, 1), D(2026, 8, 31), D(2026, 3, 1), D(2026, 5, 31)),
    Scenario("S03", "promotion", "ratio", "일평균 주문 수",
             "블랙프라이데이 2주간 주문 1.8배", "medium",
             "행사 기간에 주문 수와 할인이 함께 늘었다.",
             "할인 행사 효과", True, 1.8, None, 0.15, None, None,
             D(2025, 11, 17), D(2025, 11, 30), D(2025, 10, 20), D(2025, 11, 16)),
    Scenario("S04", "promotion", "ratio", "일평균 주문 수",
             "여름 할인 2주간 주문 1.5배", "medium",
             "행사 기간에 주문 수와 할인이 함께 늘었다.",
             "할인 행사 효과", True, 1.5, None, 0.15, None, None,
             D(2026, 6, 15), D(2026, 6, 28), D(2026, 5, 18), D(2026, 6, 14)),
    Scenario("S05", "category_growth", "ratio", "전체 판매 수량 중 카테고리 비중",
             "전년 같은 기간보다 비중 1.5배", "medium",
             "뷰티 비중이 전년 가을보다 높다.",
             "신상품과 SNS 노출 확대", False, 1.5, None, 0.15, None, "뷰티",
             D(2026, 9, 1), END, D(2025, 9, 1), D(2025, 11, 30)),
    Scenario("S06", "category_decline", "ratio", "전체 판매 수량 중 카테고리 비중",
             "전년 같은 기간보다 비중 30% 감소", "medium",
             "홈리빙 비중이 전년 가을보다 낮다.",
             "시장 수요 감소", False, 0.7, None, 0.15, None, "홈리빙",
             D(2026, 9, 1), END, D(2025, 9, 1), D(2025, 11, 30)),
    Scenario("S07", "delivery_complaint", "rate", "상품 리뷰 중 배송 부정 리뷰 비율",
             "배송 부정 리뷰 5% → 45%, 배송 소요일도 약 3일 증가", "high",
             "P0027의 배송 부정 리뷰와 배송 소요일이 8~9월에 함께 늘었다.",
             "출고 지연", True, 0.45, 0.05, 0.18, "P0027", None,
             D(2026, 8, 1), D(2026, 9, 30), D(2026, 4, 1), D(2026, 7, 25)),
    Scenario("S08", "quality_issue", "rate", "상품 리뷰 중 품질 부정 리뷰 비율",
             "품질 부정 리뷰 5% → 40%, 반품률도 약 3% → 12%", "high",
             "P0091의 품질 부정 리뷰와 반품률이 3~5월에 함께 늘었다.",
             "특정 생산분의 불량", False, 0.40, 0.05, 0.16, "P0091", None,
             D(2026, 3, 1), D(2026, 5, 31), D(2025, 8, 1), D(2026, 1, 31)),
    Scenario("S09", "negative_review_spike", "rate", "전체 리뷰 중 부정 리뷰 비율",
             "부정 리뷰 17% → 30%, 여러 상품에서 동시에 발생", "medium",
             "2월 9~28일에 전체 부정 리뷰 비율과 배송 소요일이 함께 높다.",
             "설 연휴 물량 집중", True, 0.30, 0.17, 0.08, None, None,
             D(2026, 2, 9), D(2026, 2, 28), D(2025, 12, 15), D(2026, 2, 4)),
    Scenario("S10", "chronic_complaint", "rate", "상품 리뷰 중 사이즈 부정 리뷰 비율",
             "기간 내내 25%, 같은 카테고리 다른 상품은 6% 안팎", "medium",
             "P0008에는 '작게 나왔다'는 불만이 전 기간 반복된다.",
             "사이즈 표기와 실측의 차이", False, 0.25, 0.06, 0.08, "P0008"),
    Scenario("S11", "high_rating_complaint", "structural", "4~5점 리뷰 중 불만이 포함된 비율",
             "4~5점 리뷰의 약 8%에 불만이 포함", "low",
             "별점만 보면 놓치는 불만이 있다.",
             "전반적으로 만족해 별점은 높게 준 것", False, 0.08, None, 0.02),
    Scenario("S12", "channel_conversion_gap", "structural", "검색 전환율 / SNS광고 전환율",
             "검색이 SNS광고의 약 2.5배", "medium",
             "유입 경로별 전환율이 다르다.",
             "방문 시점의 구매 의도 차이", False, 2.5, None, 0.15),
    Scenario("S13", "repeat_purchase_gap", "structural", "상위 20% 고객의 주문 비중",
             "구매 고객 상위 20%가 주문의 약 55%", "medium",
             "주문이 일부 고객에게 몰려 있다.",
             "고객 충성도 차이", False, 0.55, None, 0.05),
    Scenario("S14", "new_vs_existing", "structural", "재구매 / 첫 구매 평균 주문 금액",
             "재구매 주문 금액이 첫 구매의 약 1.25배", "low",
             "첫 구매와 재구매의 주문 금액이 다르다.",
             "신뢰가 쌓이며 구매 폭이 넓어짐", False, 1.25, None, 0.10),
    Scenario("S15", "dormant_customers", "structural", "구매 고객 중 180일 이상 미구매 비율",
             "종료일 기준 약 35%", "medium",
             "구매 이력이 있지만 180일 넘게 주문이 없는 고객이 있다.",
             "이탈", False, 0.35, None, 0.05),
    Scenario("C01", "control_stable", "control", "카테고리 내 판매 수량 점유율",
             "일상적인 변동만 있음", "none", "P0015에는 지속적인 변화가 없다.",
             "없음", False, 1.0, None, 0.20, "P0015", None,
             D(2026, 6, 1), END, D(2025, 12, 1), D(2026, 5, 31)),
    Scenario("C02", "control_seasonal_drop", "control", "카테고리 내 판매 수량 점유율",
             "가을 판매량은 줄지만 카테고리 내 점유율은 그대로", "none",
             "P0068의 가을 판매 감소는 카테고리 전체와 같은 폭이다.",
             "계절성 (상품 문제가 아님)", True, 1.0, None, 0.20, "P0068", None,
             D(2026, 9, 1), END, D(2026, 6, 1), D(2026, 8, 31)),
]
TARGET_PRODUCTS = [s.target_product_id for s in SCENARIOS if s.target_product_id]
