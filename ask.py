"""터미널에서 질문을 받아 관련 진단을 찾고, 요약과 근거를 보여 준다.

    python ask.py "키보드 판매 왜 줄었어?"

입력은 output/insights.json과 data/raw/products.csv(상품 이름)뿐이다.
LLM은 질문의 뜻을 고르고 요약 문장을 쓴다. 진단 고르기, 날짜 계산, 근거, 원인 판정은 코드가 한다.
.env에 ANTHROPIC_API_KEY가 없거나 호출이 실패하면 낱말 방식으로 찾는다. 모델은 PULSE_MODEL로 바꾼다.
"""
import csv
import json
import re
import sys
from datetime import date
from pathlib import Path

from understand import gap, understand, windows

ROOT = Path(__file__).parent
DEFAULT_MODEL = "claude-haiku-5-5"
SYSTEM = """당신은 쇼핑몰 진단 결과를 쉬운 한국어로 요약합니다.
주어진 근거만 보고 질문에 2~3문장으로 답하세요.
- 무엇이 언제 얼마나 달라졌는지만 씁니다. 원인 판정은 화면에 따로 나오므로 쓰지 않습니다. 원인을 아는지 모르는지도 말하지 않습니다.
- '원인', '이유', '때문', '탓', '덕분', '인해', '영향', '효과', '가능성', '추정' 같은 말을 쓰지 않습니다.
- 숫자는 근거에 적힌 그대로 씁니다. 계산, 반올림, 단위 바꾸기를 하지 않습니다.
- 진단 ID는 근거에 있는 것만 [K05] 형식으로 씁니다.
- 근거로 답할 수 없는 부분은 아예 쓰지 않습니다. 모른다는 말이나 '왜'에 대한 말을 덧붙이지 않습니다.
- '뚜렷한 변화 없음' 아래의 항목은 숫자 없이 이름만 모아 '…에는 뚜렷한 변화가 없습니다'라고 씁니다.
- 목록이나 제목 없이 문장으로만 씁니다."""
CAUSAL = "원인|이유|왜|때문|탓|덕분|인해|영향|효과|가능성|추정"  # 요약에 있으면 판정을 바꿀 수 있어 버린다
OVERSTATED = r"그대로|(?<!뚜렷한 )변화(?:가|는)? 없"  # 작은 차이를 없다고 단정하는 말

OUTSIDE = ["경쟁사", "타사", "다른 쇼핑몰", "다른 가게"]  # 이 데이터에 없는 대상
CATEGORIES = {"패션의류": ["패션", "의류"], "홈리빙": ["홈리빙"], "뷰티": ["뷰티"],
              "여름가전": ["여름가전"], "디지털액세서리": ["디지털"]}
TOPICS = {"배송": ["배송", "도착", "출고", "택배"], "상품 품질": ["품질", "불량", "고장", "결함"],
          "사이즈 및 사용성": ["사이즈", "치수", "크기"]}
COMPLAINTS = ["chronic_complaint", "negative_review_spike", "delivery_complaint", "quality_issue", "product_complaint"]
TYPES = [
    (["할인", "행사", "세일", "프로모션"], ["promotion"]),
    (["안 팔", "안팔", "덜 팔", "판매"], ["product_sales_decline", "category_decline"]),
    (["전환율", "유입", "광고", "채널", "SNS"], ["channel_conversion_gap"]),
    (["단골"], ["repeat_purchase_gap"]),
    (["재구매", "첫 구매"], ["new_vs_existing"]),
    (["휴면", "미구매", "이탈", "안 오"], ["dormant_customers"]),
    (["별점"], ["high_rating_complaint"]),
    (["계절"], ["category_seasonality"]),
    (["불만"], COMPLAINTS),
]
BROAD = ["뭐가 문제", "문제가 뭐", "문제 뭐", "무슨 문제", "어떤 문제"]
PERIOD_NOTICE = "기간 조건은 아직 반영하지 못합니다."
PERIOD = re.compile(
    r"(?:(?:20)?\d\d\s*년(?!\s*전)|20\d\d[-./]\d{1,2}(?:[-./]\d{1,2})?|\d{1,2}\s*월(?:\s*\d{1,2}\s*일)?|\d+\s*(?:개월|주일|분기)"
    r"|최근\s*\d+\s*(?:일|주|달|년)|올해|작년|재작년|지난\s*(?:달|주|해|분기)|이번\s*(?:달|주|분기)|[상하]반기|분기|어제|오늘|연초|연말|추석"
    r"|(?<![가-힣])(?:설\s*연휴|봄|가을|겨울|여름(?!\s*가전)))"
    r"(?:에는|에서|에|엔|은|는|의|부터|까지|도|간|동안)*")
BASIS = {  # 진단의 기준을 알려 주는 설명. 코드가 붙인다
    "dormant_customers": "180일 넘게 구매가 없는 고객 기준이며, 여러 번 산 고객도 포함합니다.",
    "channel_conversion_gap": "SNS광고 전체 기준이며, 인스타그램 같은 개별 매체는 구분할 수 없습니다.",
}
# 대상을 가리키지 않는 말. 이 밖의 낱말이 남으면 모르는 대상으로 본다.
COMMON = ["왜", "뭐", "무슨", "어떤", "어때", "어땠", "어떻", "언제", "잘", "있", "없", "효과", "문제", "이유", "원인", "요즘", "최근", "지금",
          "우리", "쇼핑몰", "전체", "상품", "고객", "손님", "리뷰", "주문", "방문", "구매", "매출", "연휴",
          "좀", "알려", "보여", "늘", "줄", "많", "적", "증가", "감소", "팔", "높", "낮", "이상", "생겼", "났", "됐"]
COMMON_EXACT = ["안", "덜", "더", "설", "줘", "첫", "수", "건"]


def load():
    path = ROOT / "output" / "insights.json"
    if not path.exists():
        sys.exit("진단 결과가 없습니다. 먼저 python evaluate.py를 실행하세요.")
    items = json.loads(path.read_text(encoding="utf-8"))
    with open(ROOT / "data" / "raw" / "products.csv", encoding="utf-8-sig", newline="") as f:
        products = {row["product_id"]: row["product_name"] for row in csv.DictReader(f)}
    return items, products


# --- 찾기 ---
def has(question, words):
    return any(w.lower() in question.lower() for w in words)


def named_products(words, products):
    """질문에 이름 낱말이 가장 많이 나온 상품들."""
    score = {}
    for pid, name in products.items():
        tokens = {t.lower() for t in re.findall(r"[0-9A-Za-z가-힣]+", name) if len(t) >= 2}
        n = sum(any(w.startswith(t) for w in words) for t in tokens)
        if n:
            score[pid] = n
    best = max(score.values(), default=0)
    return [pid for pid, n in score.items() if n == best]


def unknown_words(words):
    known = COMMON + [w for group in [*TOPICS.values(), *CATEGORIES.values(), *(k for k, _ in TYPES)]
                      for phrase in group for w in phrase.lower().split()]
    return [w for w in words if w not in COMMON_EXACT and not any(w.startswith(k) for k in known)]


def find(question, items, products):
    """(관련 진단 목록, 안내 문장)을 돌려준다. 확실하지 않으면 비워 둔다."""
    if has(question, OUTSIDE):
        return [], "이 데이터에는 우리 쇼핑몰의 기록만 있습니다."
    words = re.findall(r"[0-9a-z가-힣]+", question.lower())
    topics = [t for t, k in TOPICS.items() if has(question, k)]

    pids = named_products(words, products)
    if pids:
        found = [x for x in items if x["product_id"] in pids]
        if not found:
            names = ", ".join(products[p] for p in pids[:3]) + (" 등" if len(pids) > 3 else "")
            return [], f"{names}에서는 뚜렷한 문제를 찾지 못했습니다. 문제가 없다는 뜻은 아닙니다."
        on_topic = [x for x in found if x["topic"] in topics]
        if topics and not on_topic:
            return found, f"'{', '.join(topics)}' 주제의 진단은 없습니다. 같은 상품의 다른 진단을 보여 줍니다."
        return on_topic or found, ""

    cats = [c for c, k in CATEGORIES.items() if has(question, k)]
    if cats:
        found = [x for x in items if x["category"] in cats]
        return [x for x in found if not x["product_id"]] or found, ""

    unknown = unknown_words(words)
    if unknown:
        return [], f"'{', '.join(unknown)}'에 해당하는 상품이나 주제를 찾지 못했습니다."
    if topics:
        return [x for x in items if x["topic"] in topics], ""
    for keywords, types in TYPES:
        if has(question, keywords):
            return [x for x in items if x["type"] in types], ""
    if has(question, BROAD):
        return [x for x in items if x["group"] == "problem"], ""
    return [], ""


# --- 근거 ---
def fmt(value, unit):
    return f"{value * 100:.1f}%" if unit == "%" else f"{value:.1f}{unit}"


def metric_line(x):
    kind, before, during = x["type"], x["before"], x["during"]
    unit = {"promotion": "건", "new_vs_existing": "천원"}.get(kind, "%")
    b, d = fmt(before, unit), fmt(during, unit)
    if kind in ("repeat_purchase_gap", "dormant_customers", "high_rating_complaint"):
        text = d
    elif kind == "channel_conversion_gap":
        label = {round(bar["value"], 4): bar["label"] for bar in x["bars"]}
        text = f"{label[round(before, 4)]} {b} / {label[round(during, 4)]} {d}"
    elif kind == "new_vs_existing":
        text = f"첫 구매 {b} / 재구매 {d}"
    elif kind == "category_seasonality":
        text = f"다른 달 {b} / {x['months'][0]}~{x['months'][-1]}월 {d}"
    elif kind == "promotion":
        text = f"행사 전 {b} / 행사 중 {d}"
    elif kind in ("category_growth", "category_decline"):
        text = f"1년 전 {b} → 최근 {d}"
    elif kind in ("negative_review_spike", "delivery_complaint", "quality_issue", "product_complaint"):
        text = f"평소 {b} → 이 기간 {d}"
    else:
        text = f"{b} → {d}"
    return f"{x['metric']}: {text}"


def check_lines(x):
    if x["type"] == "chronic_complaint":  # 시기 비교가 아니라 같은 카테고리 상품과의 비교다
        c = x["checks"][0]
        return [f"다른 상품과 비교 ({x['metric']})",
                f"  이 상품 {fmt(c['during'], c['unit'])} / {x['category']} 다른 상품 {fmt(c['before'], c['unit'])}"]
    if not x["checks"]:
        return [] if x["cause_level"] == "linked" else ["확인 항목 기록 없음"]
    out = ["확인한 것 (이전 → 해당 기간)"]
    for title, changed in (("함께 변한 것", True), ("뚜렷한 변화 없음", False)):
        rows = [f"    - {c['label']}: {fmt(c['before'], c['unit'])} → {fmt(c['during'], c['unit'])}"
                for c in x["checks"] if c["changed"] == changed]
        out += [f"  {title}"] + (rows or ["    - 없음"])
    return out


def cause_lines(x, guess, verdict=True):
    if x["cause_level"] == "linked":
        out = ["원인 판정: 같은 시기에 함께 변한 기록이 있습니다 (증명된 원인은 아닙니다)", f"근거: {x['cause_fact']}"]
    else:
        out = ["원인 판정: 모릅니다", f"설명: {x['cause_fact']}"]
    if not verdict:
        out = out[1:]
    if guess and x["cause_guess"]:
        out.append(f"추정(확인 안 됨): {x['cause_guess']}")
    return out


def evidence(x, guess=True, verdict=True):
    """화면에 보여 줄 근거."""
    lines = [f"[{x['id']}] {x['title']}", f"기간: {x['start']} ~ {x['end']}"]
    if x["type"] != "chronic_complaint":
        lines.append(metric_line(x))
    if x["type"] in BASIS:
        lines.append(f"기준: {BASIS[x['type']]}")
    lines += cause_lines(x, guess, verdict) + check_lines(x)
    return "\n".join(lines)


def llm_evidence(x):
    """LLM에 보내는 근거. 추정과 원인 판정 줄은 뺀다. 판정은 화면에 코드가 출력한다."""
    return evidence(x, guess=False, verdict=False)


# --- 요약 ---
def read_env(path):
    """.env에서 이름과 값을 읽는다. 값은 화면에 출력하지 않는다."""
    if not path.exists():
        return {}
    found = re.findall(r"""(?m)^[ \t]*(?:export[ \t]+)?(\w+)[ \t]*=[ \t]*(?:"([^"\n]*)"|'([^'\n]*)'|([^\s#]*))""",
                       path.read_text(encoding="utf-8-sig"))
    return {name: a or b or c for name, a, b, c in found if a or b or c}


def numbers(text):
    """(숫자, % 여부) 목록. 50%와 50.0%는 같은 값이다."""
    text = re.sub(r"K\d+", " ", text)
    return [(float(n.replace(",", "")), bool(p)) for n, p in re.findall(r"(\d+(?:,\d{3})*(?:\.\d+)?)\s*(%|퍼센트)?", text)]


def problem_with(summary, shown, ids):
    """요약을 버려야 하는 이유. 문제가 없으면 None. shown은 LLM에 보낸 근거 문장이다."""
    if not summary:
        return "응답이 비어 있습니다."
    bad = sorted(set(re.findall(r"[Kk]\d+", summary)) - set(ids))
    if bad:
        return f"근거에 없는 진단 ID가 있습니다 ({', '.join(bad)})."
    known = numbers(shown)
    values, percents = {v for v, _ in known}, {v for v, p in known if p}
    bad = [f"{v:g}{'%' if p else ''}" for v, p in numbers(summary) if v not in (percents if p else values)]
    if bad:
        return f"근거에 없는 숫자가 있습니다 ({', '.join(bad)})."
    word = re.search(CAUSAL, summary)
    if word:
        return f"원인을 판단하는 말이 있습니다 ({word.group()})."
    word = re.search(OVERSTATED, summary)
    if word:
        return f"변화가 없다고 단정하는 말이 있습니다 ({word.group()})."
    return None


def summarize(question, found, client, model):
    """(요약, 버린 이유). 둘 중 하나는 None이다."""
    shown = "\n\n".join(llm_evidence(x) for x in found)
    request = f"질문: {question}\n\n근거:\n{shown}"
    content = request
    for _ in range(2):  # 검사에 걸리면 이유를 알려 주고 한 번만 다시 쓰게 한다
        try:
            response = client.messages.create(model=model, max_tokens=4000, system=SYSTEM,
                                              messages=[{"role": "user", "content": content}])
        except Exception as error:  # 오류 내용에는 키나 요청이 섞일 수 있어 종류만 알린다
            return None, f"LLM 호출에 실패했습니다 ({type(error).__name__})."
        if response.stop_reason != "end_turn":
            return None, f"응답이 끝까지 오지 않았습니다 ({response.stop_reason})."
        summary = "".join(b.text for b in response.content if b.type == "text").strip()
        why = problem_with(summary, shown, [x["id"] for x in found])
        if not why:
            return summary, None
        content = f"{request}\n\n앞서 쓴 답:\n{summary}\n\n이 답은 쓸 수 없습니다. {why}\n같은 근거로 다시 써 주세요."
    return None, why


def make_client(key):
    """(클라이언트, 만들지 못한 이유)"""
    if not key:
        return None, ".env에 ANTHROPIC_API_KEY가 없습니다."
    try:
        import anthropic
    except ImportError:
        return None, "anthropic 라이브러리가 없습니다 (pip install anthropic)."
    return anthropic.Anthropic(api_key=key, timeout=30, max_retries=1), None


# --- 답 ---
def select(intent, items, products):
    """LLM이 고른 뜻으로 진단을 고른다. (진단 목록, 안내 문장, 넓은 질문인지). 시기는 여기서 보지 않는다."""
    if intent["status"] == "not_in_data":
        return [], "이 데이터에 없는 내용이라 답할 수 없습니다.", False
    if intent["status"] == "unclear":
        return [], "질문을 이해하지 못했습니다.", False
    types, pids, cats = intent["types"], intent["products"], intent["categories"]
    if pids or cats:
        found = [x for x in items if (x["product_id"] in pids if pids else x["category"] in cats)]
        if not found:
            names = ", ".join([products[p] for p in pids[:3]] or cats)
            return [], f"{names}에서는 뚜렷한 문제를 찾지 못했습니다. 문제가 없다는 뜻은 아닙니다.", False
        on_type = [x for x in found if x["type"] in types]
        if types and not on_type:
            return found, "질문한 유형의 진단은 없습니다. 같은 대상의 다른 진단을 보여 줍니다.", False
        if not types and not pids:
            on_type = [x for x in found if not x["product_id"]]
        return on_type or found, "", False
    if types:
        return [x for x in items if x["type"] in types], "", False
    return [x for x in items if x["group"] == "problem"], "", True


def within(found, period, items):
    """시기와 겹치는 진단만 남긴다. (진단 목록, 안내 문장들, 시기를 반영했는지)"""
    end = date.fromisoformat(max(x["end"] for x in items))
    start = date.fromisoformat(min(x["start"] for x in items))
    spans = windows(period, end)
    if spans is None:
        return found, [], False
    if not any(a <= end and b >= start for a, b in spans):
        return [], [f"그 시기의 데이터는 없습니다 (데이터 기간: {start} ~ {end})."], True
    kept = [x for x in found if gap(x, spans) == 0]
    if kept or not found:
        return kept, [], True
    near = min(found, key=lambda x: gap(x, spans))
    return [], ["그 시기에는 뚜렷한 문제를 찾지 못했습니다.",
                f"가장 가까운 진단: {near['title']} ({near['start']} ~ {near['end']})"], True


def answer(question, items, products, client=None, model=DEFAULT_MODEL, missing="LLM을 연결하지 않았습니다."):
    """화면에 출력할 답 전체. client가 없으면 missing을 알리고 낱말 방식으로 찾아 근거만 보여 준다."""
    intent, why_not = understand(question, products, list(CATEGORIES), client, model) if client else (None, missing)
    has_period = bool(PERIOD.search(question))
    lines, applied, broad = [], False, False
    if intent is None:  # 낱말 방식. 시기는 반영하지 못하므로 기간 표현을 빼고 찾는다
        lines.append(f"낱말 방식으로 찾았습니다: {why_not}")
        found, note = find(PERIOD.sub(" ", question), items, products)
        broad = has(question, BROAD)
    else:
        found, note, broad = select(intent, items, products)
        has_period = has_period or bool(intent["period"])
    period_lines = []
    if intent and intent["period"] and intent["status"] == "ok":
        found, period_lines, applied = within(found, intent["period"], items)
    out = [PERIOD_NOTICE] if has_period and not applied else []
    out += lines
    if not found:
        if period_lines:
            out += period_lines
        else:
            if "뚜렷한 문제를 찾지 못했습니다" not in note:
                out.append("관련 진단이 없습니다.")
            out += [note] if note else []
        return "\n".join(out)
    limit = len(found) if broad else 3
    summary, why = summarize(question, found[:limit], client, model) if client else (None, missing)
    out.append(f"요약 (LLM 작성)\n{summary}" if summary else f"요약 없음: {why}")
    if note:
        out.append(note)
    blocks = ["\n".join(out)]
    blocks += [evidence(x) for x in found[:limit]]
    if len(found) > limit:
        blocks.append(f"그 밖의 관련 진단: {', '.join(x['id'] for x in found[limit:])}")
    return "\n\n".join(blocks)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    question = " ".join(sys.argv[1:]).strip() or input("질문: ").strip()
    env = read_env(ROOT / ".env")
    client, missing = make_client(env.get("ANTHROPIC_API_KEY"))
    print(answer(question, *load(), client=client, model=env.get("PULSE_MODEL", DEFAULT_MODEL), missing=missing))


if __name__ == "__main__":
    main()
