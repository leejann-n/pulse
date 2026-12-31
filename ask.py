"""터미널에서 질문을 받아 관련 진단을 찾고, 요약과 근거를 보여 준다.

    python ask.py "키보드 판매 왜 줄었어?"

입력은 output/insights.json과 data/raw/products.csv(상품 이름)뿐이다.
LLM은 질문의 뜻을 고르는 데만 쓴다. 진단 고르기, 날짜 계산, 요약, 근거, 원인 판정은 코드가 한다.
.env에 ANTHROPIC_API_KEY가 없거나 호출이 실패하면 낱말 방식으로 찾는다. 모델은 PULSE_MODEL로 바꾼다.
"""
import csv
import json
import re
import sys
from datetime import date
from pathlib import Path

from understand import COMPARE, LABELS, gap, understand, windows

ROOT = Path(__file__).parent
DEFAULT_MODEL = "claude-sonnet-5-6"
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
UNCLEAR = "질문을 이해하지 못했습니다."
ASK_BACK = "질문을 정확히 이해하지 못했습니다. 혹시 이걸 찾으셨나요?"
EXAMPLES = ["지금 뭐가 문제야?", "키보드 판매 왜 줄었어?", "할인 행사 효과 있었어?"]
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


def matching(items, types, pids, cats, topics):
    """(유형, 대상, 주제에 모두 맞는 진단, 대상과 주제만 맞는 진단). 안 맞는 진단으로 대신하지 않는다."""
    target = [x for x in items if (x["product_id"] in pids if pids else not cats or x["category"] in cats)]
    about = [x for x in target if not topics or x["topic"] in topics]
    found = [x for x in about if not types or x["type"] in types]
    if cats and not (pids or types or topics):  # 카테고리만 물으면 카테고리 진단을 먼저 보여 준다
        found = [x for x in found if not x["product_id"]] or found
    return found, about


def searched(products, types, pids, cats, topics, found, about):
    """무엇을 찾아봤는지. 유형은 그것 때문에 걸러졌을 때만 덧붙인다."""
    subject = ", ".join([products[p] for p in pids[:3]] or cats) + (" 등" if len(pids) > 3 else "")
    labels = "·".join(LABELS[t] for t in types)
    what = f"{', '.join(topics)} 불만" if topics else ""
    if labels and ((about and not found) or not (subject or topics)):
        what = f"{what}({labels})" if what else labels
    return f"{subject}의 {what}" if subject and what else subject or what


def not_found(what):
    return f"{what}에서는 뚜렷한 문제를 찾지 못했습니다. 문제가 없다는 뜻은 아닙니다."


def safe_title(x, products):
    """되물을 때 보여 줄 제목. 상품 이름 밖에 숫자가 있는 제목은 숫자 없는 이름으로 바꾼다."""
    name = products.get(x["product_id"])
    if not re.search(r"\d", x["title"].replace(name or "", "")):
        return x["title"]
    return f"{name or x['category'] or '쇼핑몰 전체'} {LABELS[x['type']]}"


def suggestions(intent, items):
    """되물을 때 보여 줄 진단 (최대 3개). 읽은 대상이나 주제가 없으면 빈 목록."""
    pids, cats, topics = intent["products"], intent["categories"], intent["topics"]
    return matching(items, [], pids, cats, topics)[1][:3] if pids or cats or topics else []


def find(question, items, products):
    """낱말 방식. (관련 진단 목록, 안내 문장)을 돌려준다. 확실하지 않으면 비워 둔다."""
    if has(question, OUTSIDE):
        return [], "이 데이터에는 우리 쇼핑몰의 기록만 있습니다."
    words = re.findall(r"[0-9a-z가-힣]+", question.lower())
    topics = [t for t, k in TOPICS.items() if has(question, k)]
    types = next((types for keywords, types in TYPES if has(question, keywords)), [])
    pids = named_products(words, products)
    cats = [] if pids else [c for c, k in CATEGORIES.items() if has(question, k)]

    if not (pids or cats):
        unknown = unknown_words(words)
        if unknown:
            return [], f"'{', '.join(unknown)}'에 해당하는 상품이나 주제를 찾지 못했습니다."
        if not (topics or types):
            return ([x for x in items if x["group"] == "problem"] if has(question, BROAD) else []), ""

    found, about = matching(items, types, pids, cats, topics)
    if found:
        return found, ""
    return [], not_found(searched(products, types, pids, cats, topics, found, about))


# --- 근거 ---
def fmt(value, unit):
    return f"{value * 100:.1f}%" if unit == "%" else f"{value:.1f}{unit}"


def channel_rates(x):
    """모든 유입 경로의 전환율을 높은 순서로."""
    bars = sorted(x["bars"], key=lambda bar: -bar["value"])
    return ", ".join(f"{bar['label']} {fmt(bar['value'], '%')}" for bar in bars)


def metric_line(x):
    kind, before, during = x["type"], x["before"], x["during"]
    unit = {"promotion": "건", "new_vs_existing": "천원"}.get(kind, "%")
    b, d = fmt(before, unit), fmt(during, unit)
    if kind in ("repeat_purchase_gap", "dormant_customers", "high_rating_complaint"):
        text = d
    elif kind == "channel_conversion_gap":
        text = channel_rates(x)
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


def cause_lines(x):
    if x["cause_level"] == "linked":
        out = ["원인 판정: 같은 시기에 함께 변한 기록이 있습니다 (증명된 원인은 아닙니다)", f"근거: {x['cause_fact']}"]
    else:
        out = ["원인 판정: 모릅니다", f"설명: {x['cause_fact']}"]
    if x["cause_guess"]:
        out.append(f"추정(확인 안 됨): {x['cause_guess']}")
    return out


def evidence(x):
    """화면에 보여 줄 근거."""
    lines = [f"[{x['id']}] {x['title']}", f"기간: {x['start']} ~ {x['end']}"]
    if x["type"] != "chronic_complaint":
        lines.append(metric_line(x))
    if x["type"] in BASIS:
        lines.append(f"기준: {BASIS[x['type']]}")
    lines += cause_lines(x) + check_lines(x)
    return "\n".join(lines)


def panel_evidence(x, summary):
    """화면의 질문 답변 창에 보여 줄 근거. 요약에 이미 있는 기간, 비율, 판정은 되풀이하지 않는다.

    rows 함께 확인한 기록, notes 요약과 표에 없는 설명, guess 확인 안 된 추정.
    """
    rows = []
    if x["type"] != "chronic_complaint":  # 다른 상품과의 비교는 요약에 두 비율이 모두 있다
        rows = [{"label": c["label"], "before": fmt(c["before"], c["unit"]), "during": fmt(c["during"], c["unit"]),
                 "changed": c["changed"]} for c in x["checks"]]
    moved = [r["label"] for r in rows if r["changed"]]
    notes = [f"기준: {BASIS[x['type']]}"] if x["type"] in BASIS else []
    for sentence in re.split(r"(?<=\.)\s+", x["cause_fact"]):
        told = sentence.rstrip(".") in summary
        in_table = rows and ("뚜렷한 변화가 없" in sentence or any(label in sentence for label in moved))
        if not (told or in_table):
            notes.append(sentence)
    return {"rows": rows, "notes": notes, "guess": x["cause_guess"]}


# --- 설정 ---
def read_env(path):
    """.env에서 이름과 값을 읽는다. 값은 화면에 출력하지 않는다."""
    if not path.exists():
        return {}
    found = re.findall(r"""(?m)^[ \t]*(?:export[ \t]+)?(\w+)[ \t]*=[ \t]*(?:"([^"\n]*)"|'([^'\n]*)'|([^\s#]*))""",
                       path.read_text(encoding="utf-8-sig"))
    return {name: a or b or c for name, a, b, c in found if a or b or c}


# --- 요약 ---
def period_text(x):
    """특정 시기를 다루는 진단의 "언제부터 언제까지". 전체 기간이나 해마다 반복되는 진단은 빈 글자."""
    if x["group"] == "structure" or x["type"] in ("chronic_complaint", "category_seasonality"):
        return ""
    start, end = date.fromisoformat(x["start"]), date.fromisoformat(x["end"])
    day = lambda d, year: (f"{d.year}년 " if year else "") + f"{d.month}월 {d.day}일"
    return f"{day(start, True)}부터 {day(end, start.year != end.year)}까지"


def change_sentence(x, products):
    """무엇이 얼마나 변했는지. 시기 비교가 아닌 진단은 '늘었다' 대신 비교한 값을 쓴다."""
    kind, before, during = x["type"], x["before"], x["during"]
    unit = {"promotion": "건", "new_vs_existing": "천원"}.get(kind, "%")
    b, d = fmt(before, unit), fmt(during, unit)
    name = products.get(x["product_id"]) or x["category"] or "쇼핑몰 전체"
    moved = "늘었습니다" if during > before else "줄었습니다"
    if kind == "chronic_complaint":
        return f"{name}의 {x['metric']}은 {d}로, {x['category']} 다른 상품({b})보다 {'높습니다' if during > before else '낮습니다'}."
    if kind == "category_seasonality":
        months = f"{x['months'][0]}~{x['months'][-1]}월"
        return f"{name}의 {x['metric']}은 {months}에 {d}, 다른 달에 {b}입니다."
    if kind == "channel_conversion_gap":
        return f"{x['metric']}은 {channel_rates(x)}입니다."
    if kind == "repeat_purchase_gap":
        return f"{x['metric']}은 {d}입니다."
    if kind == "new_vs_existing":
        return f"{x['metric']}은 첫 구매 {b}, 재구매 {d}입니다."
    if kind == "dormant_customers":
        count = (x.get("impact") or {}).get("count")
        return f"구매 고객 중 {d}{f'({count:,}명)' if count else ''}는 180일 넘게 구매가 없습니다."
    if kind == "high_rating_complaint":
        return f"별점 4~5점 리뷰의 {d}에 불만이 담겨 있습니다."
    if kind == "promotion":
        return f"{x['metric']}이 행사 전 {b}에서 행사 중 {d}으로 {moved}."
    if kind in ("category_growth", "category_decline"):
        return f"{name}의 {x['metric']}이 1년 전 {b}에서 최근 {d}로 {moved}."
    if kind in ("negative_review_spike", "delivery_complaint", "quality_issue", "product_complaint"):
        return f"{name}의 {x['metric']}이 평소 {b}에서 이 기간 {d}로 {moved}."
    return f"{name}의 {x['metric']}이 {b}에서 {d}로 {moved}."


def cause_sentence(x):
    """linked면 함께 변한 항목과 숫자, unknown이면 모른다는 말과 함께 변한 항목이 있는지."""
    changed = [f"{c['label']} {fmt(c['before'], c['unit'])} → {fmt(c['during'], c['unit'])}"
               for c in x["checks"] if c["changed"]]
    if x["cause_level"] == "linked":
        if changed:
            text = f"같은 시기에 함께 변한 것은 {', '.join(changed)}입니다"
        else:  # 확인 항목이 없는 행사 진단은 사실 문장의 첫 문장에 숫자가 있다
            text = re.split(r"(?<=\.)\s+", x["cause_fact"])[0].rstrip(".")
        return f"{text} (증명된 원인은 아닙니다)."
    if x["type"] == "chronic_complaint":  # checks는 다른 상품과의 비교라서 변화가 아니다
        return "원인은 모릅니다 — 다른 상품과의 비교라서, 시기에 따라 함께 변한 항목은 확인하지 않았습니다."
    if changed:
        return f"원인은 모릅니다 — 함께 변한 것은 {', '.join(changed)}입니다."
    if x["checks"]:
        return "원인은 모릅니다 — 확인한 항목 중 뚜렷하게 함께 변한 것은 없습니다."
    return "원인은 모릅니다 — 함께 변했는지 확인한 항목은 없습니다."


def summary(x, products):
    first = change_sentence(x, products)
    if when := period_text(x):
        first = f"{when} 한 행사에서 {first}" if x["type"] == "promotion" else f"{when}, {first}"
    return f"{first} {cause_sentence(x)} {x['action']}"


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
    """LLM이 고른 뜻으로 진단을 고른다. 시기는 여기서 보지 않는다.

    (진단 목록, 안내 문장, 넓은 질문인지, 무엇을 찾아봤는지)를 돌려준다.
    """
    if intent["status"] == "not_in_data":
        return [], "이 데이터에 없는 내용이라 답할 수 없습니다.", False, ""
    if intent["status"] == "unclear":
        return [], ASK_BACK if suggestions(intent, items) else UNCLEAR, False, ""
    picked = [intent[k] for k in ("types", "products", "categories", "topics")]
    if not any(picked):  # 넓은 질문은 유형, 대상, 주제가 모두 없을 때만 인정한다
        if intent["broad"]:
            return [x for x in items if x["group"] == "problem"], "", True, "쇼핑몰의 문제"
        return [], UNCLEAR, False, ""
    found, about = matching(items, *picked)
    what = searched(products, *picked, found, about)
    return found, "" if found else not_found(what), False, what


def within(found, period, items, what):
    """시기와 겹치는 진단만 남긴다. (진단 목록, 안내 문장들, 시기를 반영했는지)"""
    start = date.fromisoformat(min(x["start"] for x in items))
    end = date.fromisoformat(max(x["end"] for x in items))
    spans = windows(period, start, end)
    if spans is None:
        return found, [], False
    if not any(a <= end and b >= start for a, b in spans):
        return [], [f"그 시기의 데이터는 없습니다 (데이터 기간: {start} ~ {end})."], True
    kept = [x for x in found if gap(x, spans) == 0]
    if kept or not found:
        return kept, [], True
    near = min(found, key=lambda x: gap(x, spans))
    return [], ["그 시기에는 뚜렷한 문제를 찾지 못했습니다.", f"찾아본 것: {what}",
                f"가장 가까운 진단: {near['title']} ({near['start']} ~ {near['end']})"], True


def unread_notice(word):
    last = word[-1]
    final = "가" <= last <= "힣" and (ord(last) - ord("가")) % 28  # 받침이 있으면 '이라는'
    return f"'{word}'{'이라는' if final else '라는'} 시기는 읽지 못해 반영하지 못했습니다."


def respond(question, items, products, client=None, model=DEFAULT_MODEL, missing="LLM을 연결하지 않았습니다."):
    """답을 나눈 값. 터미널(render)과 화면(serve.py)이 같이 쓴다.

    notices 안내, fallback 낱말 방식으로 찾은 이유(없으면 None), cards 진단별 답, more 그 밖의 진단,
    lines 진단이 없을 때의 말, suggestions 되물을 때의 제목.
    """
    intent, why_not = understand(question, products, list(CATEGORIES), client, model) if client else (None, missing)
    plain = COMPARE.sub(" ", question)  # "작년보다"처럼 비교하는 말은 시기로 보지 않는다
    has_period = bool(PERIOD.search(plain))
    reply = {"notices": [], "fallback": None, "cards": [], "more": [], "lines": [], "suggestions": []}
    period_lines, broad = [], False
    if intent is None:  # 낱말 방식. 시기는 반영하지 못하므로 기간 표현을 빼고 찾는다
        reply["fallback"] = why_not
        found, note = find(PERIOD.sub(" ", plain), items, products)
        broad = has(question, BROAD)
        reply["notices"] = [PERIOD_NOTICE] if has_period else []
    else:
        found, note, broad, what = select(intent, items, products)
        if intent["status"] == "ok" and note != UNCLEAR:  # 답하지 않을 때는 기간 안내도 뺀다
            found, period_lines, applied = within(found, intent["period"], items, what)
            notices = [unread_notice(word) for word in intent["period"]["unread"]]
            if has_period and not applied and not notices:
                notices = [PERIOD_NOTICE]
            reply["notices"] = notices
    if not found:
        if period_lines:
            reply["lines"] = period_lines
        elif note == UNCLEAR:
            reply["lines"] = [note, "이렇게 물어볼 수 있습니다:"] + [f"- {q}" for q in EXAMPLES]
        elif note == ASK_BACK:
            reply["lines"] = [note]
            reply["suggestions"] = [{"id": x["id"], "title": safe_title(x, products)} for x in suggestions(intent, items)]
        else:
            if "뚜렷한 문제를 찾지 못했습니다" not in note:
                reply["lines"].append("관련 진단이 없습니다.")
            reply["lines"] += [note] if note else []
        return reply
    limit = len(found) if broad else 3
    reply["cards"] = [{"id": x["id"], "title": x["title"], "verdict": x["cause_level"], "summary": summary(x, products),
                       "evidence": evidence(x).split("\n")[1:], "detail": panel_evidence(x, summary(x, products))}
                      for x in found[:limit]]
    reply["more"] = [{"id": x["id"], "title": x["title"]} for x in found[limit:]]
    return reply


def render(reply):
    """터미널에 출력할 글."""
    out = list(reply["notices"])
    if reply["fallback"]:
        out.append(f"낱말 방식으로 찾았습니다: {reply['fallback']}")
    cards = reply["cards"]
    if not cards:
        return "\n".join(out + reply["lines"] + [f"- {s['title']}" for s in reply["suggestions"]])
    out += ["요약"] + [f"[{c['id']}] {c['summary']}" for c in cards]
    blocks = ["\n".join(out)]
    blocks += ["\n".join([f"[{c['id']}] {c['title']}", *c["evidence"]]) for c in cards]
    if reply["more"]:
        blocks.append(f"그 밖의 관련 진단: {', '.join(x['id'] for x in reply['more'])}")
    return "\n\n".join(blocks)


def answer(question, items, products, client=None, model=DEFAULT_MODEL, missing="LLM을 연결하지 않았습니다."):
    """화면에 출력할 답 전체. client가 없으면 missing을 알리고 낱말 방식으로 찾아 근거만 보여 준다."""
    return render(respond(question, items, products, client, model, missing))


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    question = " ".join(sys.argv[1:]).strip() or input("질문: ").strip()
    env = read_env(ROOT / ".env")
    client, missing = make_client(env.get("ANTHROPIC_API_KEY"))
    print(answer(question, *load(), client=client, model=env.get("PULSE_MODEL", DEFAULT_MODEL), missing=missing))


if __name__ == "__main__":
    main()
