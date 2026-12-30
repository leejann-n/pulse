"""리뷰와 정답 라벨. 배송이 끝난 구매 상품에만 리뷰가 달린다."""
import numpy as np
import pandas as pd

from . import config as c
from . import phrases as P

TOPICS = list(P.NEG)
BASE_NEG = {"배송": .012, "상품 품질": .03, "가격": .013, "디자인": .016, "사이즈 및 사용성": .02,
            "고객 서비스": .013, "포장": .013, "기타": .010}
POS_MIX = np.array([.15, .29, .12, .16, .11, .03, .05, .09])


def _josa(word, pair):
    code = ord(word[-1]) - 0xAC00
    closed = 0 <= code < 11172 and code % 28 > 0
    return word + pair[0 if closed else 1]


def _fill(s, word, lead):
    return (s.replace("{i은}", _josa(word, "은는")).replace("{i이}", _josa(word, "이가"))
            .replace("{i을}", _josa(word, "을를")).replace("{i}", word).replace("{lead}", str(lead)))


def make_reviews(rng, orders, items, products, ph, on=True):
    d = items.merge(orders[["order_id", "customer_id", "order_date", "order_status", "delivered_date"]], on="order_id")
    d = d.merge(products[["product_id", "category"]].assign(short=ph["short"].to_numpy()), on="product_id")
    d = d[d["delivered_date"].notna()].reset_index(drop=True)
    d["lead"] = (d["delivered_date"] - d["order_date"]).dt.days
    d["review_date"] = d["delivered_date"] + pd.to_timedelta(1 + np.minimum(rng.geometric(.25, len(d)) - 1, 25), unit="D")
    d = d[d["review_date"] <= pd.Timestamp(c.END)].reset_index(drop=True)
    # 리뷰를 자주 쓰는 고객이 따로 있고, 늦게 받은 사람은 조금 더 쓴다.
    codes, _ = pd.factorize(d["customer_id"])
    w = rng.lognormal(0, .6, codes.max() + 1)[codes] * np.where(d["lead"] >= 5, 1.4, 1)
    d = d.loc[rng.choice(len(d), c.N_REVIEWS, replace=False, p=w / w.sum())]
    d = d.sort_values(["review_date", "order_item_id"]).reset_index(drop=True)

    pick = lambda seq, fold: seq[rng.choice([k for k in range(len(seq)) if k % 5 == fold])]
    any_of = lambda seq: seq[rng.integers(len(seq))]
    out, lab = [], []
    for n, r in enumerate(d.itertuples(index=False)):
        fold = int(rng.integers(5))
        say = lambda bank: pick(bank, fold)
        neg = dict(BASE_NEG)
        if r.category == "패션의류":
            neg["사이즈 및 사용성"] = .06
        late = r.lead >= 4
        if late:
            neg["배송"] = .52 if r.lead >= 5 else .30
        if r.order_status == "returned":
            neg["상품 품질"] = .40
        defect = on and r.product_id == "P0091" and pd.Timestamp(2026, 2, 25) <= r.order_date <= pd.Timestamp(2026, 5, 26)
        tight = on and r.product_id == "P0008"
        if defect:
            neg["상품 품질"] = .43
        if tight:
            neg["사이즈 및 사용성"] = .255
        u, topic, second, sentiment, complaint = rng.random(), None, None, None, False
        for k, p in neg.items():
            if u < p:
                topic, sentiment = k, "negative"
                break
            u -= p
        if topic is None:
            sentiment = "neutral" if rng.random() < .13 else "positive"

        def bad(t):
            if t == "배송" and late:
                return say(P.LATE)
            if t == "상품 품질":
                return say(P.DEFECT if defect else P.NEG[t] + P.NEG_QUALITY[r.category])
            if t == "사이즈 및 사용성" and tight:
                return say(P.TIGHT)
            return say(P.NEG[t])

        def good_topic():
            while True:
                t = TOPICS[rng.choice(8, p=POS_MIX)]
                if not (t == "배송" and r.lead > 2):  # 늦게 받고 배송을 칭찬하지 않게 한다
                    return t

        def good(t):
            return say(P.POS[t] + P.POS_QUALITY[r.category] if t == "상품 품질" else P.POS[t])

        if sentiment == "negative":
            body, complaint = bad(topic), True
        elif sentiment == "positive":
            topic = good_topic()
            body = good(topic)
            if rng.random() < .045:
                second = any_of([t for t in P.MINOR if t != topic])
                body += any_of([". ", ". 근데 ", ". 다만 "]) + say(P.MINOR[second])
                complaint = True
            elif rng.random() < .38:
                second = any_of([t for t in TOPICS if t != topic and not (t == "배송" and r.lead > 2)])
                body += any_of([". ", "! ", " 그리고 "]) + good(second)
        elif rng.random() < .4:  # 칭찬과 불만이 비슷하게 섞인 글
            second = good_topic()
            topic = any_of([t for t in TOPICS if t not in (second, "기타") and not (t == "상품 품질" and defect)])
            body = good(second) + any_of(P.JOIN) + bad(topic)
            complaint = True
        else:
            topic = any_of(list(P.NEU))
            body = say(P.NEU[topic])

        short = second is None and not (defect or tight or late) and rng.random() < .035
        if short:
            topic = "기타"
            text = P.SHORT[sentiment][fold]
        else:
            tail = any_of(P.DETAIL[sentiment])
            start = "" if ("는데" in body[:14] or "후기" in body or "샀" in body) else any_of(P.OPEN)
            if any(k in start and any(x in tail for x in v) for k, v in P.CLASH.items()):
                tail = ""
            text = start + body + (any_of([". ", " ", ".. "]) + tail if tail else "")
        text = _fill(text, r.short, r.lead)
        if rng.random() < .18:
            for a, b in P.TYPO:
                if a in text:
                    text = text.replace(a, b, 1)
                    break
        if rng.random() < .10:
            text = text.replace(" ", "", int(rng.integers(1, 4)))
        if rng.random() < .30:
            text += any_of(P.TAIL[sentiment])
        elif rng.random() < .3 and text[-1] not in ".!~":
            text += "."
        dist = {"negative": [.42, .33, .12, .09, .04], "neutral": [.01, .10, .52, .32, .05],
                "positive": [0, .005, .035, .22, .74]}[sentiment]
        rid = f"R{n + 1:05d}"
        out.append((rid, r.customer_id, r.product_id, r.order_id, r.review_date, int(rng.choice(5, p=dist)) + 1, text))
        lab.append((rid, sentiment, topic, second, complaint, fold))
    return (pd.DataFrame(out, columns=["review_id", "customer_id", "product_id", "order_id", "review_date", "rating", "review_text"]),
            pd.DataFrame(lab, columns=["review_id", "sentiment_label", "topic_label", "secondary_topic", "has_complaint", "eval_fold"]))
