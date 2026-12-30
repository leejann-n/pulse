"""가상 데이터 생성.  python generate_data.py"""
import json
from pathlib import Path

import numpy as np

from datagen import config, issues, master, orders, reviews, sessions
from datagen.scenarios import SCENARIOS
from datagen.schema import REVIEW_LABELS, TABLES

DATA = Path(__file__).parent / "data"


def build(seed=config.SEED, on=True):
    """on=False면 상황을 하나도 심지 않은 평범한 쇼핑몰이 나온다(오탐 시험용)."""
    r = [np.random.default_rng(s) for s in np.random.SeedSequence(seed).spawn(7)]
    t = {}
    t["products"], ph = master.make_products(r[0])
    t["customers"], ch = master.make_customers(r[1], on)
    t["orders"], t["order_items"] = orders.make_orders(r[2], t["customers"], ch, t["products"], ph, on)
    t["website_sessions"] = sessions.make_sessions(r[3], t["customers"], ch, t["orders"], on)
    t["reviews"], labels = reviews.make_reviews(r[4], t["orders"], t["order_items"], t["products"], ph, on)
    for name, cols in TABLES.items():
        df = t[name][list(cols)].copy()
        for col, (kind, _) in cols.items():
            if kind == "date":
                df[col] = df[col].dt.strftime("%Y-%m-%d")
        t[name] = df
    raw, log = issues.inject(r[5], t)
    return t, raw, labels[list(REVIEW_LABELS)], log


def write(out, clean, raw, labels, log, seed=config.SEED):
    for sub in ("clean", "raw", "ground_truth"):
        (out / sub).mkdir(parents=True, exist_ok=True)
    for sub, tables in (("clean", clean), ("raw", raw)):
        for name in TABLES:
            tables[name].to_csv(out / sub / f"{name}.csv", index=False)
    labels.to_csv(out / "ground_truth" / "review_labels.csv", index=False)
    for name, records in (("business_scenarios", [s.to_dict() for s in SCENARIOS]), ("data_quality_issues", log)):
        body = {"synthetic": True, "note": "가상 데이터입니다.", "seed": seed, "records": records}
        (out / "ground_truth" / f"{name}.json").write_text(
            json.dumps(body, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    clean, raw, labels, log = build()
    write(DATA, clean, raw, labels, log)
    for name in TABLES:
        print(f"{name:<18} clean {len(clean[name]):>7,}행   raw {len(raw[name]):>7,}행")
    print(f"삽입한 오류 {len(log)}건, 시나리오 {len(SCENARIOS)}개")
