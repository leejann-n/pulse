"""data/의 CSV와 ground_truth만 읽어 검증한다. 생성 코드에서는 표 정의(schema)만 가져온다."""
import json
import sys
from pathlib import Path

import pandas as pd

from datagen.schema import FOREIGN_KEYS, REVIEW_LABELS, SENTIMENTS, TABLES, TOPICS

DATA = Path(__file__).parent / "data"
failed = []


def check(name, bad, detail=""):
    ok = not bad
    print(f"  {'통과' if ok else '실패'}  {name}" + (f"  ({detail})" if detail else ""))
    if not ok:
        failed.append(name)


def load(sub, name):
    return pd.read_csv(DATA / sub / f"{name}.csv", dtype=str, keep_default_na=False)


def truth(name):
    return json.loads((DATA / "ground_truth" / f"{name}.json").read_text(encoding="utf-8"))["records"]


def typed():
    t = {}
    for name, cols in TABLES.items():
        df = load("clean", name)
        for col, (kind, nullable) in cols.items():
            if kind == "date":
                df[col] = pd.to_datetime(df[col].replace("", None), format="%Y-%m-%d")
            elif kind in ("integer", "smallint"):
                df[col] = df[col].astype(int)
            elif kind == "boolean":
                df[col] = df[col] == "True"
            elif nullable:
                df[col] = df[col].replace("", None)
        t[name] = df
    return t


def check_clean(t, labels):
    print("\n[1] 정상 데이터 (clean)")
    for name, df in t.items():
        nulls = {k: int(v) for k, v in df.isna().sum().items() if v}
        print(f"  {name:<18}{len(df):>8,}행 {df.shape[1]:>3}열  빈 값 {nulls or '없음'}")
    for name, cols in TABLES.items():
        df = t[name]
        check(f"{name}: 컬럼, PK 중복, 필수값", list(df.columns) != list(cols) or df.iloc[:, 0].duplicated().any()
              or any(df[k].isna().any() for k, v in cols.items() if not v[1]))
    for child, col, parent in FOREIGN_KEYS:
        v = t[child][col].dropna()
        check(f"FK {child}.{col} → {parent}", not v.isin(t[parent].iloc[:, 0]).all())
    o, i, r, s = t["orders"], t["order_items"], t["reviews"], t["website_sessions"]
    lo, hi = o["order_date"].min(), o["order_date"].max()
    for df, col in ((o, "order_date"), (o, "shipped_date"), (o, "delivered_date"), (r, "review_date"), (s, "session_date")):
        check(f"{col} 범위", df[col].min() < lo or df[col].max() > hi, f"{df[col].min():%Y-%m-%d} ~ {df[col].max():%Y-%m-%d}")
    check("수량, 단가, 할인액 범위", (i["quantity"] < 1).any() or (i["quantity"] > 10).any() or (i["unit_price"] <= 0).any()
          or (i["discount"] < 0).any() or (i["discount"] > i["quantity"] * i["unit_price"]).any())
    line = (i["quantity"] * i["unit_price"] - i["discount"]).groupby(i["order_id"]).sum()
    check("주문 총액 재계산", (o["order_id"].map(line) + o["shipping_fee"] != o["total_amount"]).any())
    oi = i.merge(o, on="order_id").merge(t["products"], on="product_id").merge(t["customers"], on="customer_id")
    check("주문일 ≥ 가입일, 출시일", (oi["order_date"] < oi["signup_date"]).any() or (oi["order_date"] < oi["launch_date"]).any())
    check("주문일 ≤ 출고일 ≤ 배송 완료일", (o["shipped_date"] < o["order_date"]).any() or (o["delivered_date"] < o["shipped_date"]).any())
    check("취소 주문에는 배송일 없음", o.loc[o["order_status"] == "cancelled", ["shipped_date", "delivered_date"]].notna().any().any())
    key = ["order_id", "product_id", "customer_id"]
    j = r.merge(oi[key + ["delivered_date"]], on=key, how="left", indicator=True)
    check("리뷰가 실제 구매와 연결, 구매당 1개", (j["_merge"] != "both").any() or len(j) != len(r) or r.duplicated(key).any())
    check("리뷰 작성일 > 배송 완료일", not (j["review_date"] > j["delivered_date"]).all())
    a, b, k, d = (s[x] for x in ("viewed_product", "added_to_cart", "started_checkout", "completed_purchase"))
    check("퍼널 순서", ((b & ~a) | (k & ~b) | (d & ~k)).any())
    m = s[d].merge(o, on="order_id")
    check("구매 완료 세션과 주문 1:1", len(m) != len(o) or d.sum() != len(o) or s.loc[~d, "order_id"].notna().any()
          or (m["session_date"] != m["order_date"]).any() or (m["customer_id_x"] != m["customer_id_y"]).any())
    check("리뷰 라벨", list(labels.columns) != list(REVIEW_LABELS) or set(labels["review_id"]) != set(r["review_id"])
          or not labels["sentiment_label"].isin(SENTIMENTS).all() or not labels["topic_label"].isin(TOPICS).all())
    long = r["review_text"].str.len() > 8
    dup = r["review_text"][long].duplicated(keep=False).mean()
    check("똑같은 문장 5% 이하", dup > .05, f"{dup:.1%}, 짧은 글 제외")


def check_raw(clean):
    print("\n[2] 오류를 넣은 데이터 (raw): 찾아낸 오류와 기록이 정확히 같은가")
    found = set()
    raw = {n: load("raw", n) for n in TABLES}
    for name, cols in TABLES.items():
        df = raw[name]
        pk = df.iloc[:, 0]
        add = lambda kind, col, mask: found.update((kind, name, col, int(x) + 1) for x in df.index[mask])
        add("duplicate_row", None, df.duplicated())
        for col, (kind, nullable) in cols.items():
            v = df[col]
            if not nullable:
                add("missing_value", col, v == "")
            if kind == "date":
                add("bad_date_format", col, (v != "") & (~v.str.fullmatch(r"20\d\d-\d\d-\d\d")))
        for child, col, parent in FOREIGN_KEYS:
            if child == name:
                add("broken_reference", col, (df[col] != "") & ~df[col].isin(clean[parent].iloc[:, 0]))
        if name == "order_items":
            price = df["unit_price"].astype(int)
            q = df["quantity"].astype(int)
            add("invalid_price", "unit_price", (price <= 0) | (price > clean["products"]["price"].max() * 2)
                | (price > df["product_id"].map(clean["products"].set_index("product_id")["price"]).fillna(1e12) * 3))
            add("invalid_quantity", "quantity", (q <= 0) | (q > 10))
    log = {(e["issue_type"], e["table"], e["column"], e["row_number"]) for e in truth("data_quality_issues")}
    for kind in sorted({x[0] for x in log | found}):
        a, b = {x for x in found if x[0] == kind}, {x for x in log if x[0] == kind}
        check(kind, a != b, f"찾음 {len(a)} / 기록 {len(b)}")


def measure(t, labels):
    """시나리오별로 (비교값, 측정값)을 CSV에서 다시 계산한다."""
    o, r = t["orders"], t["reviews"].merge(labels, on="review_id").merge(t["products"][["product_id", "category"]], on="product_id")
    i = t["order_items"].merge(o[["order_id", "order_date"]], on="order_id").merge(t["products"][["product_id", "category"]], on="product_id")
    neg_topic = {"S07": "배송", "S08": "상품 품질", "S10": "사이즈 및 사용성"}
    buyers = o.sort_values(["order_date", "order_id"])
    for s in truth("business_scenarios"):
        a, b, x, y = (pd.Timestamp(s[k]) if s[k] else None for k in ("start_date", "end_date", "baseline_start", "baseline_end"))
        sid, base = s["scenario_id"], None

        def share(lo, hi):
            w = i[i["order_date"].between(lo, hi)]
            if s["target_product_id"]:
                cat = i.loc[i["product_id"] == s["target_product_id"], "category"].iat[0]
                w = w[w["category"] == cat]
                return w.loc[w["product_id"] == s["target_product_id"], "quantity"].sum() / w["quantity"].sum()
            return w.loc[w["category"] == s["target_category"], "quantity"].sum() / w["quantity"].sum()

        if s["scenario_type"] == "promotion":
            value = o["order_date"].between(a, b).sum() / ((b - a).days + 1) / (o["order_date"].between(x, y).sum() / ((y - x).days + 1))
        elif s["kind"] in ("ratio", "control"):
            value = share(a, b) / share(x, y)
        elif sid == "S09":
            neg = r["sentiment_label"] == "negative"
            value, base = neg[r["review_date"].between(a, b)].mean(), neg[r["review_date"].between(x, y)].mean()
        elif s["kind"] == "rate":
            hit = (r["sentiment_label"] == "negative") & (r["topic_label"] == neg_topic[sid])
            mine = r["product_id"] == s["target_product_id"]
            value = hit[mine & r["review_date"].between(a, b)].mean()
            base = hit[mine & r["review_date"].between(x, y)].mean() if x is not None else \
                hit[~mine & (r["category"] == r.loc[mine, "category"].iat[0])].mean()
        elif sid == "S11":
            value = (r.loc[r["rating"] >= 4, "has_complaint"] == "True").mean()
        elif sid == "S12":
            cvr = t["website_sessions"].groupby("acquisition_channel")["completed_purchase"].mean()
            value = cvr["검색"] / cvr["SNS광고"]
        elif sid == "S13":
            n = o["customer_id"].value_counts()
            value = n.iloc[:round(len(n) * .2)].sum() / n.sum()
        elif sid == "S14":
            first = ~buyers["customer_id"].duplicated()
            value = buyers.loc[~first, "total_amount"].mean() / buyers.loc[first, "total_amount"].mean()
        else:
            last = o.groupby("customer_id")["order_date"].max()
            value = ((o["order_date"].max() - last).dt.days >= 180).mean()
        yield s, base, float(value)


def check_scenarios(t, labels):
    print("\n[3] 심어 둔 상황과 대조군")
    for s, base, value in measure(t, labels):
        relative = s["kind"] in ("ratio", "control") or s["scenario_id"] in ("S12", "S14")
        tol = s["tolerance"] * (s["expected"] if relative else 1)
        note = f"기대 {s['expected']:.2f} ± {tol:.2f}, 실측 {value:.2f}"
        if base is not None:
            note += f", 비교 구간 {base:.2f}"
        weak = base is not None and value < base * 1.4
        check(f"{s['scenario_id']} {s['expected_pattern']}", abs(value - s["expected"]) > tol or weak, note)


if __name__ == "__main__":
    t = typed()
    labels = load("ground_truth", "review_labels")
    check_clean(t, labels)
    check_raw(t)
    check_scenarios(t, labels)
    print("\n모든 검증 통과" if not failed else f"\n실패 {len(failed)}건: {failed}")
    sys.exit(bool(failed))
