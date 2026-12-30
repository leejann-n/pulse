"""raw 데이터에서 이상 신호를 찾고, 다른 데이터와 맞춰 보며 원인을 어디까지 말할 수 있는지 정한다.

심어 둔 시나리오나 정답은 읽지 않는다.
cause_level
  linked  : 다른 기록에서 같은 시기에 함께 변한 요인을 찾았다
  unknown : 확인해 본 요인 중에는 없다. 지금 데이터로는 원인을 말할 수 없다
cause_fact  : 데이터에서 확인한 사실
cause_guess : 확인하지 못한 추정. 없으면 None. cause_fact에는 추정을 섞지 않는다
"""
import numpy as np
import pandas as pd

from .stats import burst, step, z_two

MIN_BURST = 10     # 불만 급증으로 볼 최소 점수
MIN_STEP = 14      # 판매 변화로 볼 최소 점수
TOPIC_TYPE = {"배송": "delivery_complaint", "상품 품질": "quality_issue"}


def basket_sentence(first, repeat):
    """첫 구매와 재구매에서 한 번에 담는 개수가 뚜렷하게 다를 때만 문장을 만든다. 아니면 빈 문자열."""
    a, b = first.mean(), repeat.mean()
    if min(len(first), len(repeat)) < 30 or max(a, b) / min(a, b) < 1.1:
        return ""
    se = np.sqrt(first.var() / len(first) + repeat.var() / len(repeat))
    if not abs(b - a) > 3 * se:
        return ""
    return f"한 번에 담는 상품 개수는 첫 구매 평균 {a:.1f}개, 재구매 평균 {b:.1f}개입니다."


def chronic_text(topic):
    """반복되는 불만의 (사실 문장, 할 일). 치수 이야기는 사이즈 주제에만 한다."""
    fact = "특정 시기가 아니라 처음부터 반복됐습니다."
    if topic == "사이즈 및 사용성":
        return (fact + " 실측 치수가 없어 치수가 맞는지는 확인하지 못했습니다.",
                "실제 상품을 재서 상세 페이지의 치수표와 비교하고, 다르면 안내를 먼저 고치세요.")
    return fact, "반복되는 불만 리뷰를 읽고 상품과 안내 문구부터 확인하세요."


class Diagnosis:
    def __init__(self, t, reviews):
        self.t, self.r = t, reviews
        self.o, self.l, self.p, self.s = t["orders"], t["lines"], t["products"], t["website_sessions"]
        self.start, self.end = self.o["order_date"].min(), self.o["order_date"].max()
        self.days = (self.end - self.start).days + 1
        self.weeks = -(-self.days // 7)
        self.name = self.p.set_index("product_id")["product_name"]
        self.cat = self.p.set_index("product_id")["category"]
        self.o["lead"] = (self.o["delivered_date"] - self.o["order_date"]).dt.days
        self.o["prep"] = (self.o["shipped_date"] - self.o["order_date"]).dt.days
        self.l = self.l.merge(self.o[["order_id", "lead", "prep"]], on="order_id")
        self.l["week"] = (self.l["order_date"] - self.start).dt.days // 7
        r = self.r
        r["week"] = (r["review_date"] - self.start).dt.days // 7
        r["negative"] = r["sentiment"] == "negative"
        r["category"] = r["product_id"].map(self.cat)
        self.out = []

    def date(self, week):
        return self.start + pd.Timedelta(days=int(week) * 7)

    def weekly(self, df, value=None):
        w = df["week"].to_numpy()
        return np.bincount(w, None if value is None else df[value], minlength=self.weeks).astype(float)

    def add(self, type_, title, score, **k):
        k = {"product_id": None, "category": None, "topic": None, "start": self.start, "end": self.end, "checks": [],
             "cause_fact": None, "cause_guess": None, "cause_level": "unknown", "action": None, "follow_up": None, "series": None,
             "quotes": [], "group": "problem", **k}
        k["start"], k["end"] = (pd.Timestamp(k[x]).strftime("%Y-%m-%d") for x in ("start", "end"))
        self.out.append({"type": type_, "title": title, "score": round(float(score), 1), **k})

    # --- 원인 확인: 같은 시기에 함께 변한 것이 있는가 ---
    def compare(self, lines, a, b, days_before=120):
        """[a, b] 주문과 그 직전 기간을 비교한다."""
        inside = lines[lines["order_date"].between(a, b)]
        before = lines[lines["order_date"].between(a - pd.Timedelta(days=days_before), a - pd.Timedelta(days=1))]
        if len(before) < 30:
            before = lines[~lines["order_date"].between(a, b)]
        checks = []

        def put(key, label, x, y, unit, changed):
            checks.append({"key": key, "label": label, "before": round(float(y), 3), "during": round(float(x), 3),
                           "unit": unit, "changed": bool(changed)})

        put("prep", "주문부터 출고까지", inside["prep"].mean(), before["prep"].mean(), "일",
            inside["prep"].mean() - before["prep"].mean() >= .4)
        ti, tb = inside["lead"] - inside["prep"], before["lead"] - before["prep"]
        put("transit", "출고부터 도착까지", ti.mean(), tb.mean(), "일", ti.mean() - tb.mean() >= .4)
        di, db = (x[x["order_status"].isin(["delivered", "returned"])]["order_status"] == "returned" for x in (inside, before))
        put("return", "반품률", di.mean(), db.mean(), "%", z_two(di.sum(), len(di), db.sum(), len(db)) > 2.3 and di.mean() > db.mean() * 1.8)
        pi, pb = (x["amount"].sum() / x["quantity"].sum() / 1000 for x in (inside, before))
        put("price", "개당 실제 판매가", pi, pb, "천원", abs(pi / pb - 1) >= .07)
        return checks

    def review_check(self, rows, a, b):
        x, y = rows[rows["review_date"].between(a, b)], rows[rows["review_date"] < a]
        z = z_two(x["negative"].sum(), len(x), y["negative"].sum(), len(y))
        return {"key": "reviews", "label": "부정 리뷰 비율", "before": round(float(y["negative"].mean()), 3),
                "during": round(float(x["negative"].mean()), 3), "unit": "%", "changed": bool(z > 2.6)}

    def quotes(self, rows, n=3):
        x = rows.assign(size=rows["review_text"].str.len()).query("8 < size < 60").drop_duplicates("review_text")
        x = x.sort_values("size", ascending=False).iloc[::max(1, len(x) // n)][:n]
        return [{"date": f"{q.review_date:%Y-%m-%d}", "rating": int(q.rating), "text": q.review_text} for q in x.itertuples()]

    # --- 탐지 ---
    def product_sales(self):
        l, launched = self.l, self.p.set_index("product_id")["launch_date"]
        for cat, rows in l.groupby("category"):
            old = [x for x in self.p.loc[self.p["category"] == cat, "product_id"] if launched[x] <= self.start]
            grid = rows[rows["product_id"].isin(old)].pivot_table(index="week", columns="product_id", values="quantity",
                                                                 aggfunc="sum", fill_value=0).reindex(range(self.weeks), fill_value=0)
            whole = grid.sum(axis=1).to_numpy()
            for pid in grid:
                part = grid[pid].to_numpy()
                score, w, before, after = step(part, whole, 8)
                score /= 1.4  # 수량이 묶음으로 팔려 변동이 더 큰 점을 감안
                if score < MIN_STEP or .72 < after / before < 1.4:
                    continue
                down, a = after < before, self.date(w)
                mine = l[l["product_id"] == pid]
                checks = self.compare(mine, a, self.end) + [self.review_check(self.r[self.r["product_id"] == pid], a, self.end)]
                hit = [x for x in checks if x["changed"]]
                lost = (before / (1 - before) * (whole[w:] - part[w:]).sum() - part[w:].sum())
                unit = mine["amount"].sum() / mine["quantity"].sum()
                self.add("product_sales_decline" if down else "product_sales_growth",
                         f"{self.name[pid]} 판매가 {'절반 수준으로 줄었습니다' if .4 < after / before < .6 else '줄었습니다' if down else '늘었습니다'}",
                         score, product_id=pid, category=cat, start=a, group="problem" if down else "change",
                         metric="카테고리 내 판매 비중", before=before, during=after, checks=checks,
                         impact={"label": "놓친 매출 추정", "won": int(lost * unit)} if down else None,
                         cause_fact=", ".join(x["label"] for x in hit) + " 변화와 시기가 겹칩니다." if hit else
                         "가격, 배송, 반품, 리뷰 어디에도 같은 시기의 뚜렷한 변화가 없습니다.",
                         cause_guess=None if hit else "경쟁 상품이나 노출 순위처럼 이 데이터에 없는 요인일 수 있습니다.",
                         cause_level="linked" if hit else "unknown",
                         action="같은 시기에 나온 경쟁 상품과 쇼핑몰 안 노출 위치가 바뀌었는지 확인하세요." if not hit else "겹친 요인부터 되돌려 보세요.",
                         follow_up=f"카테고리 내 판매 비중이 {before:.0%} 수준으로 돌아오는지 4주간 확인",
                         series={"label": "카테고리 내 판매 비중", "values": self.smooth(part, whole), "unit": "%"})

    def smooth(self, k, n, w=4):
        k, n = pd.Series(k).rolling(w, min_periods=1).sum(), pd.Series(n).rolling(w, min_periods=1).sum()
        return [round(float(x), 4) if x == x else 0 for x in (k / n.replace(0, np.nan)).fillna(0)]

    def categories(self):
        l = self.l
        m = l.assign(m=l["order_date"].dt.to_period("M")).pivot_table(index="m", columns="category", values="quantity", aggfunc="sum")
        share = m.div(m.sum(axis=1), axis=0)
        recent = l["order_date"] > self.end - pd.Timedelta(days=91)
        year = l["order_date"].between(self.end - pd.Timedelta(days=455), self.end - pd.Timedelta(days=365))
        w_all = np.maximum(self.weekly(l, "quantity"), 1)
        # 한 카테고리가 크면 나머지 비중은 저절로 준다. 그래서 비중만 보지 않고 다른 카테고리들의 증가율과도 비교한다.
        # 이미 따로 보고한 상품은 빼서 같은 문제를 두 번 말하지 않는다.
        flagged = [x["product_id"] for x in self.out if x["product_id"]]
        q_rest = l["quantity"].where(~l["product_id"].isin(flagged), 0)
        growth = q_rest[recent].groupby(l["category"]).sum() / q_rest[year].groupby(l["category"]).sum()
        growth = pd.Series({k: v / growth.drop(k).median() for k, v in growth.items()})
        for cat in share:
            series = {"label": "전체 판매 중 비중", "values": self.smooth(self.weekly(l[l["category"] == cat], "quantity"), w_all), "unit": "%"}
            idx = share[cat] / share[cat].groupby((np.arange(len(share)) // 12)).transform("median")
            by = idx.groupby(idx.index.month).min()
            peak = by[by >= 1.35]
            if len(peak):
                months = "~".join(str(x) for x in ([peak.index.min(), peak.index.max()] if len(peak) > 1 else [peak.index[0]]))
                last = share[cat][share.index.month.isin(peak.index)].index
                seen = ", ".join(f"{y}년" for y in sorted(set(last.year)))
                last = last[last.year == last.year.max()]
                self.add("category_seasonality", f"{cat}은 {seen} {months}월에 몰렸습니다", 50, category=cat, group="change",
                         start=last.min().start_time, end=last.max().end_time, months=[int(x) for x in peak.index],
                         metric="전체 판매 중 비중", before=float(share[cat][~share.index.month.isin(peak.index)].median()),
                         during=float(share[cat][share.index.month.isin(peak.index)].mean()),
                         cause_fact=f"{seen} 모두 같은 달에 몰렸습니다. 기온 데이터는 없어 기온과의 관계는 확인하지 못했습니다.",
                           cause_guess="계절성으로 보입니다.",
                         action=f"{peak.index.min()}월 전에 재고와 광고를 준비하세요.", follow_up="다음 해 같은 달의 비중 비교", series=series)
            q = l["quantity"]
            k1, n1 = q[recent & (l["category"] == cat)].sum(), q[recent].sum()
            k0, n0 = q[year & (l["category"] == cat)].sum(), q[year].sum()
            ratio, z = (k1 / n1) / (k0 / n0), z_two(k1, n1, k0, n0) / 1.3
            if abs(z) > 4 and not .82 < ratio < 1.22 and not .85 < growth[cat] < 1.2 and (ratio > 1) == (growth[cat] > 1):
                up = ratio > 1
                self.add("category_growth" if up else "category_decline",
                         f"{cat} 비중이 1년 전보다 {abs(ratio - 1):.0%} {'커졌습니다' if up else '줄었습니다'}", abs(z), category=cat,
                         start=self.end - pd.Timedelta(days=90), group="change" if up else "problem",
                         metric="전체 판매 중 비중", before=float(k0 / n0), during=float(k1 / n1),
                         cause_fact="작년 같은 기간과 비교한 값입니다. 수요 변화인지 노출 변화인지는 이 데이터로 구분할 수 없습니다.",
                         action="잘 팔리는 상품 위주로 재고와 기획전을 늘려 보세요." if up else "판매가 준 상품부터 가격과 상세 페이지를 점검하세요.",
                         follow_up="다음 달에도 작년 같은 달보다 비중이 유지되는지 확인", series=series)

    def promotions(self):
        day = lambda df, v=None: np.bincount((df["order_date"] - self.start).dt.days, v, minlength=self.days)
        rate = pd.Series(day(self.l, (self.l["discount"] > 0).astype(float)) / np.maximum(day(self.l), 1))
        n = day(self.o)
        on = (rate > max(rate.median() * 2.5, .3)).to_numpy().copy()
        on[1:-1] |= on[:-2] & on[2:]  # 하루만 빠진 날은 이어진 것으로 본다
        edges = np.flatnonzero(np.diff(np.concatenate([[0], on.astype(int), [0]])))
        for a, b in zip(edges[::2], edges[1::2]):
            if b - a < 5:
                continue
            base = n[max(0, a - 28):a].mean()
            after = n[b:b + 14].mean() / base if b + 14 <= self.days else None
            lift = n[a:b].mean() / base
            text = f"할인 적용 비율이 {rate.median():.0%}에서 {rate[a:b].mean():.0%}로 오른 기간과 주문 증가 기간이 일치합니다."
            guess = None
            if after:
                text += f" 행사 뒤 2주 주문은 평소의 {after:.2f}배입니다."
                guess = "앞당겨 산 효과는 크지 않은 것으로 보입니다." if after > .9 else "수요를 앞당긴 부분이 있는 것으로 보입니다."
            self.add("promotion", f"할인 행사 동안 주문이 {lift:.1f}배로 늘었습니다", (lift - 1) * np.sqrt(base * (b - a)), group="change",
                     start=self.start + pd.Timedelta(days=int(a)), end=self.start + pd.Timedelta(days=int(b - 1)),
                     metric="하루 평균 주문", before=float(base), during=float(n[a:b].mean()), cause_fact=text, cause_guess=guess, cause_level="linked",
                     action="할인액을 뺀 마진까지 비교해 다음 행사의 할인율을 정하세요.", follow_up="행사로 들어온 신규 고객의 90일 안 재구매율",
                     series={"label": "주간 주문 수", "values": [int(x) for x in self.weekly(self.l.drop_duplicates("order_id"))], "unit": "건"})

    def complaints(self):
        r = self.r
        # 1) 여러 상품에서 동시에 늘어난 불만
        site = []
        total = self.weekly(r)
        for topic in r["topic"].unique():
            hits = self.weekly(r[r["negative"] & (r["topic"] == topic)])
            score, a, b, p1, p0 = burst(hits, total, hits.sum() / total.sum(), range(2, 9))
            if score >= MIN_BURST and p1 > p0 * 1.8:
                rows = r[r["negative"] & (r["topic"] == topic) & r["week"].between(a, b - 1)]
                if rows["product_id"].nunique() >= 10 and rows["product_id"].value_counts(normalize=True).iloc[0] < .4:
                    site.append((score, topic, a, b, p1, p0, rows))
        for score, topic, a, b, p1, p0, rows in site:
            lo, hi = self.date(a), min(self.date(b) - pd.Timedelta(days=1), self.end)
            checks = self.compare(self.l, lo - pd.Timedelta(days=5), hi - pd.Timedelta(days=3))
            fact, guess, level = self.explain(topic, checks)
            neg = r[r["week"].between(a, b - 1)]["negative"].mean()
            self.add("negative_review_spike", f"쇼핑몰 전체에서 {topic} 불만이 늘었습니다", score, topic=topic, start=lo, end=hi,
                     metric=f"{topic} 부정 리뷰 비율", before=p0, during=p1, checks=checks, cause_fact=fact, cause_guess=guess, cause_level=level,
                     impact={"label": "불만을 남긴 상품", "count": int(rows["product_id"].nunique())},
                     action="해당 기간 출고 물량과 택배사별 소요일을 확인하고, 다음 연휴에는 도착 예정일을 미리 늘려 안내하세요."
                     if level == "linked" else "리뷰를 직접 읽고 공통점을 찾으세요.",
                     follow_up=f"{topic} 부정 리뷰 비율이 {p0:.0%} 안팎으로 돌아오는지 확인", quotes=self.quotes(rows),
                     series={"label": f"{topic} 부정 리뷰 비율", "values": self.smooth(self.weekly(r[r['negative'] & (r['topic'] == topic)]), total), "unit": "%"},
                     overall=float(neg))
        # 2) 한 상품에 몰린 불만
        for pid, mine in r.groupby("product_id"):
            if len(mine) < 25:
                continue
            n = self.weekly(mine)
            peers = r[(r["category"] == self.cat[pid]) & (r["product_id"] != pid)]
            for topic in sorted(set(mine["topic"]) - {"기타"}):  # '기타'는 고칠 대상을 짚어 주지 못한다
                bad = mine[mine["negative"] & (mine["topic"] == topic)]
                peer = ((peers["negative"]) & (peers["topic"] == topic)).mean()
                hits = self.weekly(bad)
                score, a, b, p1, p0 = burst(hits, n, peer, range(3, 19))
                whole = len(bad) / len(mine)
                chronic = whole > max(peer * 2.2, .1) and z_two(len(bad), len(mine), peer * len(peers), len(peers)) > 5
                split = [((bad["week"] // 26) == h).sum() / max(((mine["week"] // 26) == h).sum(), 1) for h in range(4)]
                chronic = chronic and min(split) > peer * 1.3
                k = bad["week"].between(a, b - 1).sum()
                series = {"label": f"{topic} 부정 리뷰 비율", "values": self.smooth(hits, n, 8), "unit": "%"}
                if chronic:
                    fact, todo = chronic_text(topic)
                    checks = [{"key": "peer", "label": f"{self.cat[pid]} 다른 상품의 비율", "before": round(float(peer), 3),
                               "during": round(whole, 3), "unit": "%", "changed": True}]
                    self.add("chronic_complaint", f"{self.name[pid]}에 {topic} 불만이 계속됩니다", 30, product_id=pid,
                             category=self.cat[pid], topic=topic, metric=f"{topic} 부정 리뷰 비율", before=float(peer), during=whole,
                             checks=checks, impact={"label": "같은 불만 리뷰", "count": len(bad)}, series=series, quotes=self.quotes(bad),
                             cause_fact=fact,
                             cause_guess="상품 자체나 안내 문구의 문제로 보입니다.",
                             action=todo,
                             follow_up=f"안내를 고친 뒤 {topic} 부정 리뷰가 {whole:.0%}에서 줄어드는지 확인")
                    continue
                if score < MIN_BURST or k < 6 or p1 < p0 * 2.5:
                    continue
                lo, hi = self.date(a), min(self.date(b) - pd.Timedelta(days=1), self.end)
                if any(topic == x[1] and x[2] <= a and b <= x[3] for x in site):
                    continue  # 쇼핑몰 전체 현상에 포함된다
                lines = self.l[self.l["product_id"] == pid]
                checks = self.compare(lines, lo - pd.Timedelta(days=5), hi - pd.Timedelta(days=3))
                fact, guess, level = self.explain(topic, checks)
                self.add(TOPIC_TYPE.get(topic, "product_complaint"), f"{self.name[pid]}에 {topic} 불만이 몰렸습니다", score, product_id=pid,
                         category=self.cat[pid], topic=topic, start=lo, end=hi, metric=f"{topic} 부정 리뷰 비율", before=p0, during=p1,
                         checks=checks, cause_fact=fact, cause_guess=guess, cause_level=level, series=series, quotes=self.quotes(bad[bad["week"].between(a, b - 1)]),
                         impact={"label": "이 기간 구매 고객", "count": int(lines[lines["order_date"].between(lo, hi)]["customer_id"].nunique())},
                         action={"배송": "이 상품의 재고 위치와 출고 대기 기록을 확인하고, 상세 페이지의 도착 예정일을 실제에 맞추세요.",
                                 "상품 품질": "이 기간에 나간 물량의 생산분을 확인하고, 불량이 확인되면 같은 생산분의 출고를 멈추세요."}.get(topic, "리뷰를 읽고 공통된 불만부터 고치세요."),
                         follow_up=f"{topic} 부정 리뷰 비율이 {p0:.0%} 안팎으로 돌아오는지 확인")

    @staticmethod
    def explain(topic, checks):
        """(확인한 사실, 추정, cause_level)을 돌려준다."""
        c = {x["key"]: x for x in checks}
        moved = lambda k: f"{c[k]['before']:.1f}일에서 {c[k]['during']:.1f}일로"
        if topic == "배송":
            if c["prep"]["changed"] and not c["transit"]["changed"]:
                return f"주문부터 출고까지가 {moved('prep')} 늘었고, 택배 이동 시간에는 뚜렷한 변화가 없습니다. 택배사보다 출고 단계에서 늦어졌습니다.", None, "linked"
            if c["transit"]["changed"]:
                return f"출고부터 도착까지가 {moved('transit')} 늘었습니다. 택배 구간에서 늦어졌습니다.", None, "linked"
            return "배송 기록상 소요일에는 뚜렷한 변화가 없습니다.", "분실이나 안내 문제처럼 기록에 없는 원인일 수 있습니다.", "unknown"
        if topic == "상품 품질" and c["return"]["changed"]:
            return (f"반품률도 {c['return']['before']:.0%}에서 {c['return']['during']:.0%}로 함께 올랐습니다. "
                    "생산분 기록이 없어 결함인지는 확인하지 못했습니다."), "실제 결함일 가능성이 높습니다.", "unknown"
        show = lambda x, v: f"{v:.1%}" if x["unit"] == "%" else f"{v:.1f}{x['unit']}"
        moved_rows = [f"{x['label']} {show(x, x['before'])} → {show(x, x['during'])}" for x in checks if x["changed"]]
        if moved_rows:
            return f"리뷰 외의 기록에서 함께 변한 항목이 있습니다 ({', '.join(moved_rows)}).", None, "unknown"
        return "리뷰 외의 기록에서는 뚜렷하게 함께 변한 것을 찾지 못했습니다.", None, "unknown"

    def structure(self):
        s, o, r = self.s, self.o, self.r
        g = s.groupby("acquisition_channel")["completed_purchase"].agg(["mean", "sum", "size"]).sort_values("mean")
        g = g[g["sum"] >= 100]
        big = g[g["size"] >= len(s) * .15]
        lo, hi = big.index[0], big.index[-1]
        search = "검색" if "검색" in big.index and lo != "검색" else hi
        ratio = big.loc[search, "mean"] / big.loc[lo, "mean"]
        if ratio > 1.4:
            self.add("channel_conversion_gap", f"{lo} 방문은 {search}보다 구매로 덜 이어집니다", 40, group="structure", metric="구매 전환율",
                     before=float(big.loc[search, "mean"]), during=float(big.loc[lo, "mean"]), value=float(ratio),
                     cause_fact=f"방문의 {big.loc[lo, 'size'] / len(s):.0%}가 {lo}인데 전환율은 {ratio:.1f}배 차이입니다. 방문자의 구매 의도 차이인지 도착 페이지 문제인지는 구분할 수 없습니다.",
                     action=f"{lo}의 도착 페이지를 두 가지로 나눠 시험해 보세요.", follow_up=f"{lo} 전환율",
                     bars=[{"label": k, "value": round(float(v), 4)} for k, v in g["mean"][::-1].items()])
        n = o["customer_id"].value_counts()
        top = n.iloc[:round(len(n) * .2)].sum() / n.sum()
        if top >= .5:
            self.add("repeat_purchase_gap", f"고객 20%가 주문의 {top:.0%}를 만듭니다", 30, group="structure", metric="상위 20% 고객의 주문 비중",
                     value=float(top), before=.2, during=float(top), cause_fact="주문 횟수의 차이는 뚜렷하지만 무엇이 단골을 만들었는지는 이 데이터에 없습니다.",
                     action="상위 고객이 첫 구매에서 산 상품을 신규 고객에게 먼저 보여 주세요.", follow_up="신규 고객의 90일 안 재구매율")
        b = o.sort_values(["order_date", "order_id"])
        b = b.assign(total=b["total_amount"].astype(int), first=~b["customer_id"].duplicated())
        m = b.groupby("first")["total"].mean()
        if m[False] / m[True] > 1.1:
            qty = b["order_id"].map(self.l.groupby("order_id")["quantity"].sum())
            basket = basket_sentence(qty[b["first"]].dropna(), qty[~b["first"]].dropna())
            self.add("new_vs_existing", f"재구매 주문은 첫 구매보다 {m[False] / m[True] - 1:.0%} 큽니다", 20, group="structure", metric="평균 주문 금액(천원)",
                     value=float(m[False] / m[True]), before=float(m[True] / 1000), during=float(m[False] / 1000),
                     cause_fact=f"{basket} 고객이 달라진 것인지, 많이 사는 고객만 남은 것인지는 구분하지 못했습니다.".strip(),
                     action="첫 구매 뒤 함께 사기 좋은 상품을 추천해 보세요.", follow_up="두 번째 주문의 상품 수")
        gap = (self.end - o.groupby("customer_id")["order_date"].max()).dt.days
        share = (gap >= 180).mean()
        if share > .25:
            self.add("dormant_customers", f"구매 고객의 {share:.0%}가 180일 넘게 오지 않았습니다", 20, group="structure", metric="180일 이상 미구매 고객",
                     value=float(share), before=0, during=float(share), impact={"label": "해당 고객", "count": int((gap >= 180).sum())},
                     cause_fact="발길이 끊긴 사실만 확인됩니다. 자세한 사정은 고객에게 물어봐야 합니다.",
                     action="마지막 구매 후 120일쯤에 안내를 보내 180일을 넘기 전에 확인하세요.", follow_up="안내를 받은 고객과 받지 않은 고객의 재구매율 차이")
        high = r[r["rating"] >= 4]
        c = high["complaint"].mean()
        if c > .05:
            rows = high[high["complaint"]]
            self.add("high_rating_complaint", f"별점 4~5점 리뷰의 {c:.0%}에 불만이 숨어 있습니다", 25, group="structure", metric="4~5점 중 불만 포함",
                     value=float(c), before=0, during=float(c), impact={"label": "해당 리뷰", "count": len(rows)}, quotes=self.quotes(rows, 4),
                     cause_fact=f"별점 4~5점 리뷰 {len(high)}건 중 {len(rows)}건에 불만이 담겨 있습니다.", action="별점과 별개로 불만이 담긴 리뷰를 따로 모아 보세요.", follow_up="불만 주제별 건수",
                     bars=[{"label": k, "value": round(float(v), 4)} for k, v in rows["topic"].value_counts(normalize=True).head(5).items()])

    def run(self):
        for f in (self.product_sales, self.categories, self.promotions, self.complaints, self.structure):
            f()
        order = {"problem": 0, "change": 1, "structure": 2}
        self.out.sort(key=lambda x: (order[x["group"]], -x["score"]))
        for n, x in enumerate(self.out, 1):
            x["id"] = f"K{n:02d}"
        return self.out


def diagnose(tables, reviews):
    return Diagnosis(tables, reviews.copy()).run()
