"""터미널에서 질문을 받아 관련 진단을 찾고, 진단 ID와 근거를 보여 준다. LLM은 쓰지 않는다.

    python ask.py "키보드 판매 왜 줄었어?"

입력은 output/insights.json과 data/raw/products.csv(상품 이름)뿐이다.
"""
import csv
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).parent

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


def cause_lines(x, guess):
    if x["cause_level"] == "linked":
        out = ["원인 판정: 같은 시기에 함께 변한 기록이 있습니다 (증명된 원인은 아닙니다)", f"근거: {x['cause_fact']}"]
    else:
        out = ["원인 판정: 모릅니다", f"설명: {x['cause_fact']}"]
    if guess and x["cause_guess"]:
        out.append(f"추정(확인 안 됨): {x['cause_guess']}")
    return out


def evidence(x, guess=True):
    """화면에 보여 줄 근거. LLM에 보낼 때는 guess=False로 추정 문장을 뺀다."""
    lines = [f"[{x['id']}] {x['title']}", f"기간: {x['start']} ~ {x['end']}"]
    if x["type"] != "chronic_complaint":
        lines.append(metric_line(x))
    lines += cause_lines(x, guess) + check_lines(x)
    return "\n".join(lines)


# --- 답 ---
def answer(question, items, products):
    """화면에 출력할 답 전체."""
    rest = PERIOD.sub(" ", question)  # 기간 표현은 빼고 찾는다
    out = [PERIOD_NOTICE] if rest != question else []
    found, note = find(rest, items, products)
    if not found:
        no_problem = "찾지 못했습니다" in note and "문제가 없다는" in note
        out += [note] if no_problem else ["관련 진단이 없습니다."] + ([note] if note else [])
        return "\n".join(out)
    if note:
        out.append(note)
    limit = len(found) if has(question, BROAD) else 3
    blocks = ["\n".join(out)] if out else []
    blocks += [evidence(x) for x in found[:limit]]
    if len(found) > limit:
        blocks.append(f"그 밖의 관련 진단: {', '.join(x['id'] for x in found[limit:])}")
    return "\n\n".join(blocks)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    question = " ".join(sys.argv[1:]).strip() or input("질문: ").strip()
    print(answer(question, *load()))


if __name__ == "__main__":
    main()
