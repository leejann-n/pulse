"""output/의 진단 결과로 화면을 만든다.

    python build_page.py          output/index.html (serve.py가 여는 화면)
    python build_page.py --demo   docs/index.html (GitHub Pages용. 저장한 답만 보여 준다)
"""
import json
import re
import sys
from pathlib import Path

import pandas as pd

import ask
from datagen.config import SHOP_NAME
from engine.clean import load

ROOT = Path(__file__).parent
SCREEN_EXAMPLES = ["선반 배송 불만은 왜 늘었어?", "키보드 판매는 왜 줄었어?", "지금 뭐가 문제야?"]
# 화면에서 서버를 부르는 부분. 데모에서는 저장한 답을 찾는 코드로 바꾼다
SERVER = re.compile(r"/\*서버\*/.*?/\*서버 끝\*/", re.S)
STORED = "const fetchReply=async q=>Object.hasOwn(D.demo,q)?[true,D.demo[q]]:[false,{error:'저장해 둔 예시 질문에만 답합니다.'}];"


def demo_answers(items, products):
    """예시 질문의 답. API를 부르지 않는 낱말 방식으로 만든다. 문장과 근거는 평소와 같은 코드가 쓴다."""
    saved = {}
    for question in SCREEN_EXAMPLES:
        reply = ask.respond(question, items, products)
        del reply["fallback"]
        saved[question] = reply
    return saved


def page(template, data, demo=False):
    html = SERVER.sub(lambda _: STORED, template) if demo else template
    body = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    return html.replace("/*DATA*/null", body)


def kpis(t, pred):
    end = t["orders"]["order_date"].max()
    mid = end - pd.Timedelta(days=365)
    pred["review_date"] = pd.to_datetime(pred["review_date"])
    out = []
    for name, unit, f in [
        ("매출", "억원", lambda a, b: t["lines"].query("order_status != 'cancelled'").pipe(lambda d: d[d["order_date"].between(a, b)])["amount"].sum() / 1e8),
        ("주문", "건", lambda a, b: t["orders"]["order_date"].between(a, b).sum()),
        ("구매 전환율", "%", lambda a, b: t["website_sessions"].pipe(lambda d: d[d["session_date"].between(a, b)])["completed_purchase"].mean()),
        ("부정 리뷰 비율(추정)", "%", lambda a, b: (pred[pred["review_date"].between(a, b)]["sentiment"] == "negative").mean()),
    ]:
        now, was = float(f(mid + pd.Timedelta(days=1), end)), float(f(mid - pd.Timedelta(days=364), mid))
        out.append({"name": name, "unit": unit, "now": now, "was": was})
    return out


if __name__ == "__main__":
    read = lambda n: json.loads((ROOT / "output" / n).read_text(encoding="utf-8"))
    t, _ = load(ROOT / "data" / "raw")
    pred = pd.read_csv(ROOT / "output" / "review_predictions.csv")
    o = t["orders"]
    week = (o["order_date"] - o["order_date"].min()).dt.days // 7
    n = week.value_counts().sort_index().tolist()
    trials = read("robustness.json")
    on, off = [x for x in trials if x["planted"]], [x for x in trials if not x["planted"]]
    data = {
        "shop": SHOP_NAME, "start": f"{o['order_date'].min():%Y-%m-%d}", "end": f"{o['order_date'].max():%Y-%m-%d}",
        "orders": n[:-1],  # 마지막 주는 며칠뿐이라 뺀다
        "kpis": kpis(t, pred), "insights": read("insights.json"), "cleaning": read("score.json")["cleaning"],
        "reviews": read("score.json")["reviews"],
        "score": {"shops": len(on), "found": sum(x["found"] for x in on), "total": sum(x["total"] for x in on),
                  "alarms": sum(len(x["false_alarms"]) for x in on), "quiet_shops": len(off),
                  "quiet_alarms": sum(len(x["false_alarms"]) for x in off),
                  "cause_ok": sum(x["cause_ok"] for x in on), "cause_total": sum(x["cause_total"] for x in on),
                  "size_wrong": sum("S11" in x["size_wrong"] for x in on)},
        # 질문 답변 시험 결과는 기록 파일에서만 가져온다
        "exams": json.loads((ROOT / "tests" / "exam_history.json").read_text(encoding="utf-8"))["exams"],
    }
    data["examples"] = SCREEN_EXAMPLES
    demo = "--demo" in sys.argv[1:]
    if demo:
        data["demo"] = demo_answers(*ask.load())
    out = ROOT / ("docs" if demo else "output") / "index.html"
    out.parent.mkdir(exist_ok=True)
    html = page((ROOT / "web" / "template.html").read_text(encoding="utf-8"), data, demo)
    out.write_text(html, encoding="utf-8")
    print(out.relative_to(ROOT).as_posix(), len(html.encode("utf-8")) // 1024, "KB", data["kpis"], data["score"])
