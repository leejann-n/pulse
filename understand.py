"""질문 이해는 LLM에 맡기고, 고른 값의 확인과 날짜 계산은 코드가 한다.

LLM에는 질문과 고를 수 있는 목록만 보낸다. 진단 내용과 숫자는 보내지 않는다.
"""
import calendar
import json
import re
from datetime import date, timedelta

TYPES = {
    "product_sales_decline": "특정 상품의 판매 감소",
    "product_sales_growth": "특정 상품의 판매 증가",
    "category_seasonality": "카테고리 판매가 특정 달에 몰림",
    "category_growth": "카테고리 판매 비중이 1년 전보다 증가",
    "category_decline": "카테고리 판매 비중이 1년 전보다 감소",
    "promotion": "할인 행사 기간의 주문 변화",
    "negative_review_spike": "특정 시기에 쇼핑몰 전체에서 불만 급증",
    "delivery_complaint": "특정 상품의 배송 불만 급증",
    "quality_issue": "특정 상품의 품질 불만 급증",
    "product_complaint": "특정 상품의 그 밖의 불만 급증",
    "chronic_complaint": "특정 상품에 계속 반복되는 불만",
    "channel_conversion_gap": "유입 경로(광고, 검색 등)별로 방문이 구매로 이어지는 정도의 차이. 광고 효과를 묻는 질문도 포함. 광고비 금액은 데이터에 없음",
    "repeat_purchase_gap": "상위 단골 고객이 차지하는 주문 비중",
    "new_vs_existing": "첫 구매와 재구매의 주문 금액 비교",
    "dormant_customers": "오랫동안 구매가 없는 고객의 비율",
    "high_rating_complaint": "별점이 높은 리뷰 속의 불만",
}
STATUS = ["ok", "not_in_data", "unclear"]
EVENTS = {
    "설": [date(2025, 1, 29), date(2026, 2, 17)],
    "추석": [date(2025, 10, 6), date(2026, 9, 25)],
    "블랙프라이데이": [date(2025, 11, 28), date(2026, 11, 27)],
}
EVENT_DAYS = 14   # 행사일 앞뒤로 포함하는 날
RECENT_DAYS = 60  # 요즘, 최근: 데이터 마지막 날 기준

SYSTEM = """당신은 쇼핑몰 진단 서비스에서 질문의 뜻을 고르는 일만 합니다. 질문에 답하지 않고 JSON만 출력합니다.
말투, 줄임말, 오타가 있어도 뜻으로 고릅니다. 값은 아래 목록에서만 고릅니다.

- types: 질문에 답할 수 있는 진단 유형. 여러 개를 고를 수 있습니다.
- products: 질문에 나온 상품의 번호. 질문에 상품이 없으면 빈 목록입니다.
- categories: 질문에 나온 카테고리. 없으면 빈 목록입니다.
- period: 질문에 나온 시기. 없으면 null입니다. 날짜를 계산하지 말고 다음 모양 중 하나로만 씁니다.
  "설", "추석", "블랙프라이데이" (연도를 말했으면 "2026 설"), "최근" (요즘, 최근),
  "올해", "작년", "이번 달", "지난달", "2026" (연도), "2026-03" (연월), "3월" (연도 없는 달)
- status:
  "ok": 아래 진단 유형으로 답할 수 있는 질문
  "not_in_data": 진단으로 답할 수 없는 질문. 앞날의 예측, 조언이나 결정, 광고비 같은 비용, 급여가 여기에 듭니다.
                 비슷한 진단을 억지로 고르지 않고 types를 비웁니다.
  "unclear": 무엇을 묻는지 알 수 없는 질문

- broad: 대상이나 주제를 정하지 않고 쇼핑몰의 문제를 넓게 묻는 질문이면 true입니다. 이때 types, products, categories는 모두 비웁니다.
  그 밖에는 false입니다. 무엇을 골라야 할지 모를 때도 false입니다."""


def _schema(categories):
    listed = lambda values: {"type": "array", "items": {"type": "string", "enum": list(values)}}
    return {"type": "object", "additionalProperties": False,
            "required": ["types", "products", "categories", "period", "status", "broad"],
            "properties": {"types": listed(TYPES), "products": {"type": "array", "items": {"type": "string"}},
                           "categories": listed(categories),
                           "period": {"anyOf": [{"type": "string"}, {"type": "null"}]},
                           "status": {"type": "string", "enum": STATUS},
                           "broad": {"type": "boolean"}}}


def understand(question, products, categories, client, model):
    """(뜻, 실패한 이유). 둘 중 하나는 None이다."""
    content = "\n".join([
        "진단 유형:", *(f"- {k}: {v}" for k, v in TYPES.items()),
        "카테고리: " + ", ".join(categories),
        "상품:", *(f"{pid} {name}" for pid, name in products.items()),
        "", f"질문: {question}"])
    try:
        response = client.messages.create(model=model, max_tokens=2000, system=SYSTEM,
                                          messages=[{"role": "user", "content": content}],
                                          output_config={"format": {"type": "json_schema", "schema": _schema(categories)}})
    except Exception as error:  # 오류 내용에는 키나 요청이 섞일 수 있어 종류만 알린다
        return None, f"질문 이해 호출에 실패했습니다 ({type(error).__name__})."
    if response.stop_reason != "end_turn":
        return None, f"질문 이해 응답이 끝까지 오지 않았습니다 ({response.stop_reason})."
    try:
        data = json.loads("".join(b.text for b in response.content if b.type == "text"))
        if data["status"] not in STATUS or not isinstance(data["broad"], bool):
            raise ValueError
        picked = {k: list(data[k]) for k in ("types", "products", "categories")}
        period = data["period"]
    except (ValueError, KeyError, TypeError):
        return None, "질문 이해 응답을 읽을 수 없습니다."
    allowed = {"types": TYPES, "products": products, "categories": categories}
    kept = {k: [v for v in values if isinstance(v, str) and v in allowed[k]] for k, values in picked.items()}
    # 고른 값이 전부 목록 밖이면 넓은 질문으로 보지 않는다
    invalid = any(picked.values()) and not any(kept.values())
    return {**kept, "broad": data["broad"], "status": "unclear" if invalid and data["status"] == "ok" else data["status"],
            "period": period if isinstance(period, str) else None}, None


# --- 시기 ---
def _month(year, month):
    return date(year, month, 1), date(year, month, calendar.monthrange(year, month)[1])


def windows(period, end):
    """시기를 (시작, 끝) 목록으로 바꾼다. end는 데이터의 마지막 날. 모르는 말이면 None."""
    text = period.replace(" ", "")
    years = [end.year - 2, end.year - 1, end.year]
    if text in ("최근", "요즘"):
        return [(end - timedelta(days=RECENT_DAYS - 1), end)]
    if text in ("올해", "작년"):
        year = end.year - (text == "작년")
        return [(date(year, 1, 1), date(year, 12, 31))]
    if text in ("이번달", "지난달"):
        day = end if text == "이번달" else end.replace(day=1) - timedelta(days=1)
        return [_month(day.year, day.month)]
    if m := re.fullmatch(r"(?:(\d{4})년?)?(설|추석|블랙프라이데이)", text):
        pad = timedelta(days=EVENT_DAYS)
        return [(d - pad, d + pad) for d in EVENTS[m[2]] if not m[1] or d.year == int(m[1])]
    if m := re.fullmatch(r"(\d{4})(?:-|년)(\d{1,2})월?", text):
        return [_month(int(m[1]), int(m[2]))] if 1 <= int(m[2]) <= 12 else None
    if m := re.fullmatch(r"(\d{1,2})월", text):
        return [_month(y, int(m[1])) for y in years] if 1 <= int(m[1]) <= 12 else None
    if m := re.fullmatch(r"(20\d\d)년?", text):
        return [(date(int(m[1]), 1, 1), date(int(m[1]), 12, 31))]
    return None


def gap(item, spans):
    """진단 기간과 시기 사이의 날짜 간격. 겹치면 0."""
    start, stop = date.fromisoformat(item["start"]), date.fromisoformat(item["end"])
    return min(max(0, (a - stop).days, (start - b).days) for a, b in spans)
