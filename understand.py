"""질문 이해는 LLM에 맡기고, 고른 값의 확인과 날짜 계산은 코드가 한다.

LLM에는 질문과 고를 수 있는 목록만 보낸다. 진단 내용과 숫자는 보내지 않는다.
"""
import calendar
import json
import re
from datetime import date, timedelta

TYPES = {  # 유형마다 "이 진단으로 답할 수 있는 것"을 LLM에 알려 준다
    "product_sales_decline": "특정 상품의 판매가 줄었는지, 함께 변한 기록이 있는지",
    "product_sales_growth": "특정 상품의 판매가 늘었는지, 함께 변한 기록이 있는지",
    "category_seasonality": "어떤 카테고리의 판매가 어느 달, 어느 계절에 몰리는지",
    "category_growth": "어떤 카테고리의 판매 비중이 1년 전보다 늘었는지",
    "category_decline": "어떤 카테고리의 판매 비중이 1년 전보다 줄었는지",
    "promotion": "할인 행사 기간에 주문이 얼마나 늘었는지, 행사가 효과 있었는지",
    "negative_review_spike": "어느 시기에 쇼핑몰 전체에서 불만이 늘었는지. 배송 불만이면 출고 단계와 택배 이동 구간 중 어디서 늦어졌는지",
    "delivery_complaint": "특정 상품의 배송 불만이 늘었는지, 출고 단계와 택배 이동 구간 중 어디서 늦어졌는지",
    "quality_issue": "특정 상품의 품질 불만이 늘었는지, 반품률이 함께 변했는지",
    "product_complaint": "특정 상품에서 배송, 품질 밖의 불만이 늘었는지",
    "chronic_complaint": "특정 상품에 처음부터 계속 반복되는 불만이 무엇인지",
    "channel_conversion_gap": "유입 경로(광고, 검색, 이메일 등)별로 방문이 구매로 이어지는 정도, 어느 경로가 높고 낮은지, 광고 경로의 효과. 광고비 금액은 데이터에 없음",
    "repeat_purchase_gap": "상위 단골 고객이 차지하는 주문 비중",
    "new_vs_existing": "첫 구매와 재구매의 주문 금액 비교",
    "dormant_customers": "오랫동안 구매가 없는 고객의 비율",
    "high_rating_complaint": "별점이 높은 리뷰에도 불만이 담겨 있는지",
}
LABELS = {  # 답에서 "무엇을 찾아봤는지" 말할 때 쓰는 짧은 이름
    "product_sales_decline": "판매 감소", "product_sales_growth": "판매 증가", "category_seasonality": "계절 판매",
    "category_growth": "판매 비중 증가", "category_decline": "판매 비중 감소", "promotion": "할인 행사 효과",
    "negative_review_spike": "전체 불만 급증", "delivery_complaint": "배송 불만 급증", "quality_issue": "품질 불만 급증",
    "product_complaint": "그 밖의 불만 급증", "chronic_complaint": "반복 불만", "channel_conversion_gap": "유입 경로별 전환율",
    "repeat_purchase_gap": "단골 주문 비중", "new_vs_existing": "첫 구매·재구매 비교",
    "dormant_customers": "장기 미구매 고객", "high_rating_complaint": "별점 높은 리뷰 속 불만",
}
TOPICS = ["배송", "상품 품질", "가격", "디자인", "사이즈 및 사용성", "고객 서비스", "포장", "기타"]  # 리뷰 불만 주제
STATUS = ["ok", "not_in_data", "unclear"]
EVENTS = {
    "설": [date(2025, 1, 29), date(2026, 2, 17)],
    "추석": [date(2025, 10, 6), date(2026, 9, 25)],
    "블랙프라이데이": [date(2025, 11, 28), date(2026, 11, 27)],
}
EVENT_DAYS = 14   # 행사일 앞뒤로 포함하는 날
RECENT_DAYS = 60  # 요즘, 최근: 데이터 마지막 날 기준
SEASONS = {"봄": 3, "여름": 6, "가을": 9, "겨울": 12}  # 시작하는 달. 석 달씩이다
MONTH_WORDS = ["이번 달", "지난달"]
# "작년보다"처럼 비교하는 말. 시기가 아니다
COMPARE = re.compile(r"(올해|작년|재작년|지난해|전년|이번\s*달|지난\s*(?:달|주|해|분기))\s*(?:보다|대비|에\s*비(?:해|하면)|[과와]\s*비교)")

SYSTEM = """당신은 쇼핑몰 진단 서비스에서 질문의 뜻을 고르는 일만 합니다. 질문에 답하지 않고 JSON만 출력합니다.
말투, 줄임말, 오타가 있어도 뜻으로 고릅니다. 값은 아래 목록에서만 고릅니다.

- types: 질문에 답할 수 있는 진단 유형. 여러 개를 고를 수 있습니다. 유형마다 적힌 "답할 수 있는 것"을 보고 고릅니다.
  상품이나 카테고리를 말했지만 어떤 종류의 일인지 말하지 않고 물으면, 추측하지 않고 빈 목록으로 둡니다.
- products: 질문에 나온 상품의 번호. 질문에 상품이 없으면 빈 목록입니다.
- categories: 질문에 나온 카테고리. 없으면 빈 목록입니다.
- topics: 질문이 말한 리뷰 불만의 주제. 주제를 말하지 않았거나 불만을 묻는 질문이 아니면 빈 목록입니다.
- period: 질문에 나온 시기를 칸에 나눠 씁니다. 날짜를 계산하지 않습니다. 말하지 않은 칸은 null, recent는 false입니다.
  event: 설, 추석, 블랙프라이데이
  year: 2026 같은 숫자, 또는 "올해", "작년"
  month: 1~12 숫자, 또는 "이번 달", "지난달"
  season: 봄, 여름, 가을, 겨울
  recent: 요즘, 요새, 최근을 말하면 true
  other: 위 칸에 넣을 수 없는 시기 표현을 질문에 적힌 그대로. 없으면 null
  "작년보다"처럼 비교하는 말은 시기가 아니므로 쓰지 않습니다.
- status:
  "ok": 아래 진단 유형으로 답할 수 있는 질문
  "not_in_data": 진단에 없는 값을 묻는 질문. 건수, 재고, 예측, 추천, 조언이나 결정, 광고비 같은 비용, 급여가 여기에 듭니다.
                 목록에 없는 상품이나 카테고리를 묻는 질문도 같습니다. 비슷한 진단을 억지로 고르지 않고 types를 비웁니다.
  "unclear": 무엇을 묻는지 알 수 없는 질문
- broad: 유형, 상품, 카테고리, 주제를 정하지 않고 가게(쇼핑몰) 전체가 괜찮은지, 무엇이 문제인지 물으면 true이고 status는 "ok"입니다.
  이때 types, products, categories, topics는 모두 비웁니다. 그 밖에는 false입니다."""


def _schema(categories):
    listed = lambda values: {"type": "array", "items": {"type": "string", "enum": list(values)}}
    either = lambda *options: {"anyOf": [*options, {"type": "null"}]}
    words = lambda values: {"type": "string", "enum": list(values)}
    period = {"type": "object", "additionalProperties": False,
              "required": ["event", "year", "month", "season", "recent", "other"],
              "properties": {"event": either(words(EVENTS)),
                             "year": either({"type": "integer"}, words(["올해", "작년"])),
                             "month": either({"type": "integer"}, words(MONTH_WORDS)),
                             "season": either(words(SEASONS)),
                             "recent": {"type": "boolean"},
                             "other": either({"type": "string"})}}
    return {"type": "object", "additionalProperties": False,
            "required": ["types", "products", "categories", "topics", "period", "status", "broad"],
            "properties": {"types": listed(TYPES), "products": {"type": "array", "items": {"type": "string"}},
                           "categories": listed(categories), "topics": listed(TOPICS),
                           "period": period, "status": {"type": "string", "enum": STATUS},
                           "broad": {"type": "boolean"}}}


def _period(raw, question):
    """LLM이 채운 칸을 확인한다. 읽지 못한 값은 unread에 모은다."""
    out = {"event": None, "year": None, "month": None, "season": None, "recent": raw["recent"] is True, "unread": []}
    checks = {"event": (lambda v: v in EVENTS, ""),
              "year": (lambda v: v in ("올해", "작년") or isinstance(v, int) and 2000 <= v <= 2099, "년"),
              "month": (lambda v: v in MONTH_WORDS or isinstance(v, int) and 1 <= v <= 12, "월"),
              "season": (lambda v: v in SEASONS, "")}
    for name, (valid, unit) in checks.items():
        value = raw[name]
        if value is None:
            continue
        if valid(value):
            out[name] = value
        else:
            out["unread"].append(f"{value}{unit}" if isinstance(value, int) else str(value))
    # 비교하는 말에만 나온 시기는 뺀다
    rest = COMPARE.sub(" ", question)
    compared = [m[1].replace(" ", "") for m in COMPARE.finditer(question)]
    for name, word in (("year", "작년"), ("year", "올해"), ("month", "지난달"), ("month", "이번 달")):
        key = word.replace(" ", "")
        if out[name] == word and key in compared and key not in rest.replace(" ", ""):
            out[name] = None
    other = raw["other"]
    if isinstance(other, str) and other.strip() and not COMPARE.search(other):
        out["unread"].append(other.strip())
    return out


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
        picked = {k: list(data[k]) for k in ("types", "products", "categories", "topics")}
        period = _period(data["period"], question)
    except (ValueError, KeyError, TypeError):
        return None, "질문 이해 응답을 읽을 수 없습니다."
    allowed = {"types": TYPES, "products": products, "categories": categories, "topics": TOPICS}
    kept = {k: [v for v in values if isinstance(v, str) and v in allowed[k]] for k, values in picked.items()}
    # 고른 값이 전부 목록 밖인 항목이 있으면, 그 조건을 빼고 답하지 않는다
    invalid = any(values and not kept[k] for k, values in picked.items())
    status = data["status"]
    if invalid and status == "ok":
        status = "unclear"
    elif not invalid and status == "unclear" and (kept["products"] or kept["categories"] or kept["topics"]):
        status = "ok"  # 대상이나 주제를 읽었으면 이해하지 못한 것이 아니다
    return {**kept, "broad": data["broad"], "status": status, "period": period}, None


# --- 시기 ---
def _month(year, month):
    return date(year, month, 1), date(year, month, calendar.monthrange(year, month)[1])


def month_span(text):
    """"2026-02" 같은 연월의 (시작, 끝)."""
    year, month = text.split("-")
    return _month(int(year), int(month))


def _season(year, name):
    first = SEASONS[name]
    last_year, last_month = (year + 1, 2) if first == 12 else (year, first + 2)
    return date(year, first, 1), _month(last_year, last_month)[1]


def windows(period, start, end):
    """시기 칸을 (시작, 끝) 목록으로 바꾼다. start, end는 데이터의 첫 날과 마지막 날. 시기가 없으면 None."""
    year = {"올해": end.year, "작년": end.year - 1}.get(period["year"], period["year"])
    years = [year] if year else list(range(start.year, end.year + 1))  # 연도가 없으면 데이터에 있는 해를 모두 본다
    month = period["month"]
    if period["event"]:
        pad = timedelta(days=EVENT_DAYS)
        return [(d - pad, d + pad) for d in EVENTS[period["event"]] if d.year in years]
    if month in MONTH_WORDS:
        day = end if month == "이번 달" else end.replace(day=1) - timedelta(days=1)
        return [_month(day.year, day.month)]
    if month:
        return [_month(y, month) for y in years]
    if period["season"]:
        return [_season(y, period["season"]) for y in years]
    if period["recent"]:
        return [(end - timedelta(days=RECENT_DAYS - 1), end)]
    if year:
        return [(date(year, 1, 1), date(year, 12, 31))]
    return None


def gap(item, spans):
    """진단 기간과 시기 사이의 날짜 간격. 겹치면 0."""
    start, stop = date.fromisoformat(item["start"]), date.fromisoformat(item["end"])
    return min(max(0, (a - stop).days, (start - b).days) for a, b in spans)
