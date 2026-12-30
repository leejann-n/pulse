"""진단 결과를 정답과 비교해 채점한다.

python evaluate.py              data/ 하나를 진단하고 output/에 저장
python evaluate.py --seeds 10   다른 시드로 새 쇼핑몰을 만들어 반복 시험 (상황을 심은 것과 심지 않은 것)
"""
import argparse
import json
import tempfile
from multiprocessing import Pool
from pathlib import Path

import pandas as pd
from sklearn.metrics import accuracy_score, f1_score

from engine.classify import predict
from engine.clean import load
from engine.diagnose import diagnose

ROOT = Path(__file__).parent
FIRST_SEED = 2001  # 1001~1005는 기준값을 조정할 때 썼으므로 최종 시험에서 제외한다
EVENTS = {"product_sales_decline", "category_seasonality", "promotion", "category_growth", "category_decline", "delivery_complaint",
          "quality_issue", "negative_review_spike", "chronic_complaint", "product_complaint", "product_sales_growth"}


def overlap(a, b):
    d = lambda s: pd.Timestamp(s)
    inter = (min(d(a["end"]), d(b["end_date"])) - max(d(a["start"]), d(b["start_date"]))).days + 1
    union = (max(d(a["end"]), d(b["end_date"])) - min(d(a["start"]), d(b["start_date"]))).days + 1
    return max(inter, 0) / union


def grade(insights, scenarios):
    """시나리오마다 종류, 대상, 기간(30% 이상 겹침)이 모두 맞아야 찾은 것으로 본다."""
    used, rows = set(), []
    for s in [x for x in scenarios if x["kind"] != "control"]:
        best = None
        for i in insights:
            if i["id"] in used or i["type"] != s["scenario_type"]:
                continue
            if s["target_product_id"] != i["product_id"] or (s["target_category"] and s["target_category"] != i["category"]):
                continue
            if s["kind"] != "structural" and overlap(i, s) < .3:
                continue
            best = i
            break
        if best:
            used.add(best["id"])
        claimed = bool(best) and best["cause_level"] == "linked"
        rows.append({"scenario_id": s["scenario_id"], "pattern": s["expected_pattern"], "found": bool(best), "insight": best and best["id"],
                     "overlap": best and round(overlap(best, s), 2),
                     "value_ok": None if not best or "value" not in best else
                     abs(best["value"] - s["expected"]) <= s["tolerance"] * (s["expected"] if s["scenario_id"] in ("S12", "S14") else 1),
                     "cause_ok": None if not best or s["kind"] == "structural" else claimed == s["cause_testable"]})
    extra = [i for i in insights if i["id"] not in used and i["type"] in EVENTS]
    controls = {s["target_product_id"] for s in scenarios if s["kind"] == "control"}
    return {"rows": rows, "found": sum(r["found"] for r in rows), "total": len(rows),
            "false_alarms": [{"id": i["id"], "title": i["title"]} for i in extra],
            "control_alarms": sum(i["product_id"] in controls for i in insights),
            "cause_ok": sum(r["cause_ok"] is True for r in rows), "cause_total": sum(r["cause_ok"] is not None for r in rows)}


def text_scores(pred, labels):
    d = pred.merge(labels, on="review_id")
    star = pd.cut(d["rating"], [0, 2, 3, 5], labels=["negative", "neutral", "positive"]).astype(str)
    f = lambda a, b: round(float(f1_score(a, b, average="macro")), 3)
    neg = d["sentiment_label"] == "negative"
    return {"sentiment_f1": f(d["sentiment_label"], d["sentiment"]), "sentiment_accuracy": round(float(accuracy_score(d["sentiment_label"], d["sentiment"])), 3),
            "star_only_f1": f(d["sentiment_label"], star), "topic_f1": f(d["topic_label"], d["topic"]),
            "topic_f1_negative": f(d.loc[neg, "topic_label"], d.loc[neg, "topic"]), "reviews": len(d)}


def run(folder):
    t, log = load(folder / "raw")
    labels = pd.read_csv(folder / "ground_truth" / "review_labels.csv")
    pred = predict(t["reviews"], labels)
    insights = diagnose(t, pred)
    scenarios = json.loads((folder / "ground_truth" / "business_scenarios.json").read_text(encoding="utf-8"))["records"]
    return t, log, pred, insights, grade(insights, scenarios), text_scores(pred, labels)


def show(g, s):
    for r in g["rows"]:
        size = "" if r["value_ok"] is not False else "크기가 정답 범위를 벗어남"
        cause = {True: "원인 판단 적절", False: "원인 판단 틀림", None: ""}[r["cause_ok"]]
        print(f"  {'찾음' if r['found'] else '놓침'}  {r['scenario_id']} {r['pattern']}  {cause}{size}")
    print(f"  찾은 상황 {g['found']}/{g['total']}, 오탐 {len(g['false_alarms'])}, 대조군 오탐 {g['control_alarms']}, 원인 판단 {g['cause_ok']}/{g['cause_total']}")
    for x in g["false_alarms"]:
        print("  오탐:", x["title"])
    print("  리뷰 분류:", s)


def trial(seed):
    """한 시드로 상황을 심은 쇼핑몰과 심지 않은 쇼핑몰을 하나씩 만들어 진단한다."""
    from generate_data import build, write
    res = []
    for on in (True, False):
        with tempfile.TemporaryDirectory() as tmp:
            clean, raw, labels, issues = build(seed, on)
            write(Path(tmp), clean, raw, labels, issues, seed)
            *_, insights, g, s = run(Path(tmp))
        false = [x["title"] for x in g["false_alarms"]] if on else [i["title"] for i in insights if i["type"] in EVENTS]
        res.append({"seed": seed, "planted": on, "false_alarms": false, "reviews": s, **({
            "found": g["found"], "total": g["total"], "missed": [r["scenario_id"] for r in g["rows"] if not r["found"]],
            "size_wrong": [r["scenario_id"] for r in g["rows"] if r["value_ok"] is False],
            "cause_ok": g["cause_ok"], "cause_total": g["cause_total"], "control_alarms": g["control_alarms"]} if on else {})})
        print({k: v for k, v in res[-1].items() if k != "reviews"}, flush=True)
    return res


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", type=int, default=0)
    n = ap.parse_args().seeds
    out = ROOT / "output"
    out.mkdir(exist_ok=True)
    if not n:
        t, log, pred, insights, g, s = run(ROOT / "data")
        show(g, s)
        dump = lambda name, x: (out / name).write_text(json.dumps(x, ensure_ascii=False, indent=1), encoding="utf-8")
        dump("insights.json", insights)
        dump("score.json", {"grade": g, "reviews": s, "cleaning": log})
        pred.drop(columns=["review_text"]).to_csv(out / "review_predictions.csv", index=False)
    else:
        with Pool(2) as pool:
            res = [x for pair in pool.imap(trial, range(FIRST_SEED, FIRST_SEED + n)) for x in pair]
        (out / "robustness.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
        on = [x for x in res if x["planted"]]
        print(f"찾은 상황 {sum(x['found'] for x in on)}/{sum(x['total'] for x in on)}, 오탐 {sum(len(x['false_alarms']) for x in on)}건, "
              f"원인 판단 {sum(x['cause_ok'] for x in on)}/{sum(x['cause_total'] for x in on)}, "
              f"상황 없는 쇼핑몰의 오탐 {sum(len(x['false_alarms']) for x in res if not x['planted'])}건")
