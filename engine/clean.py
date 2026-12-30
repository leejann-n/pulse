"""raw CSV를 읽어 분석할 수 있게 정리하고, 무엇을 어떻게 처리했는지 남긴다."""
import pandas as pd

TABLES = ["customers", "products", "orders", "order_items", "website_sessions", "reviews"]


def _dates(s):
    """2026-3-7, 2026/3/7, 2026.03.07, 20260307을 모두 읽는다. 읽을 수 없으면 비운다."""
    digits = s.str.extract(r"^(\d{4})\D?(\d{1,2})\D?(\d{1,2})$")
    iso = digits[0] + "-" + digits[1].str.zfill(2) + "-" + digits[2].str.zfill(2)
    return pd.to_datetime(iso, format="%Y-%m-%d", errors="coerce")


def load(folder):
    t = {n: pd.read_csv(folder / f"{n}.csv", dtype=str, keep_default_na=False) for n in TABLES}
    log = []

    def note(what, how, n):
        if n:
            log.append({"what": what, "how": how, "rows": int(n)})

    for n in ("orders", "reviews"):
        dup = t[n].duplicated()
        t[n] = t[n][~dup].reset_index(drop=True)
        note(f"{'주문' if n == 'orders' else '리뷰'} 중복", "한 건만 남김", dup.sum())

    o, r, i, p, s = (t[k] for k in ("orders", "reviews", "order_items", "products", "website_sessions"))
    for df, col, name in ((o, "order_date", "주문일"), (r, "review_date", "리뷰 작성일")):
        odd = ~df[col].str.fullmatch(r"\d{4}-\d\d-\d\d") | (df[col] == "0000-00-00")
        df[col] = _dates(df[col])
        note(f"{name} 표기 오류", "표준 날짜로 변환", (odd & df[col].notna()).sum())
        if df is o:  # 읽을 수 없는 주문일은 같은 주문의 방문일로 되살린다
            back = pd.to_datetime(o["order_id"].map(s[s["order_id"] != ""].set_index("order_id")["session_date"]))
            note("읽을 수 없는 주문일", "구매한 방문의 날짜로 복원", (o[col].isna() & back.notna()).sum())
            o[col] = o[col].fillna(back)
        else:
            note("읽을 수 없는 리뷰 작성일", "제외", r[col].isna().sum())
    t["reviews"] = r = r[r["review_date"].notna()].copy()
    for col in ("shipped_date", "delivered_date"):
        o[col] = _dates(o[col])
    s["session_date"] = pd.to_datetime(s["session_date"])
    p["launch_date"] = pd.to_datetime(p["launch_date"])
    p["price"] = p["price"].astype(int)

    for col in ("quantity", "unit_price", "discount"):
        i[col] = i[col].astype(int)
    known = i["product_id"].isin(p["product_id"])
    note("존재하지 않는 상품 번호", "제외", (~known).sum())
    i = i[known].copy()
    bad_q = (i["quantity"] < 1) | (i["quantity"] > 50)
    note("비정상 수량", "1개로 간주", bad_q.sum())
    i.loc[bad_q, "quantity"] = 1
    list_price = i["product_id"].map(p.set_index("product_id")["price"])
    bad_p = (i["unit_price"] <= 0) | (i["unit_price"] > list_price * 3)
    note("비정상 단가", "상품 정가로 대체", bad_p.sum())
    i.loc[bad_p, "unit_price"] = list_price[bad_p]
    t["order_items"] = i

    lost = ~r["order_id"].isin(o["order_id"])
    note("주문과 연결되지 않는 리뷰", "리뷰 내용만 사용", lost.sum())
    empty = r["review_text"] == ""
    note("내용이 빈 리뷰", "제외", empty.sum())
    r = r[~empty].reset_index(drop=True)
    r["rating"] = r["rating"].astype(int)
    t["reviews"] = r
    for col in ("viewed_product", "added_to_cart", "started_checkout", "completed_purchase"):
        s[col] = s[col] == "True"
    note("빈 지역, 결제 수단", "'미상'으로 표시", (t["customers"]["region"] == "").sum() + (o["payment_method"] == "").sum())
    t["customers"]["region"] = t["customers"]["region"].replace("", "미상")
    o["payment_method"] = o["payment_method"].replace("", "미상")

    lines = i.merge(o, on="order_id").merge(p[["product_id", "category", "price"]], on="product_id")
    lines["amount"] = lines["quantity"] * lines["unit_price"] - lines["discount"]
    t["lines"] = lines
    return t, log
