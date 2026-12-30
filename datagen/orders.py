"""주문과 주문 상세."""
import numpy as np
import pandas as pd

from . import config as c

T0 = pd.Timestamp(c.START)


def day(y, m, d):
    return (pd.Timestamp(y, m, d) - T0).days


PROMOS = [(day(2025, 11, 17), day(2025, 11, 30), 1.8), (day(2026, 6, 15), day(2026, 6, 28), 1.5)]


def _in(x, a, b):
    return (x >= a) & (x <= b)


def daily_weights(rng, on):
    d = np.arange(c.DAYS)
    dow = (T0.dayofweek + d) % 7
    w = np.array([1.12, 1.05, 1.0, .98, .9, .88, 1.07])[dow] * rng.gamma(60, 1 / 60, c.DAYS)
    w *= 1 + 0.10 * d / c.DAYS
    if on:
        for a, b, lift in PROMOS:
            w[a:b + 1] *= lift
    return w / w.sum()


def product_weights(rng, products, ph, on):
    """(일, 상품) 판매 가중치. 상황별 배수는 비중이 목표 배율이 되도록 역산한 값이다."""
    d = np.arange(c.DAYS)
    dates = T0 + pd.to_timedelta(d, unit="D")
    w = np.tile(ph["weight"].to_numpy(), (c.DAYS, 1))
    cat = products["category"].to_numpy()
    month_id = np.asarray((dates.year - 2024) * 12 + dates.month - 12)
    for k in c.CATEGORIES:  # 카테고리마다 달별로 조금씩 흔들린다
        w[:, cat == k] *= np.exp(rng.normal(0, .04, month_id.max() + 1))[month_id][:, None]
    launch = (products["launch_date"] - T0).dt.days.to_numpy()
    w[d[:, None] < launch[None, :]] = 0
    if on:
        m = np.asarray(dates.month)
        season = np.where(np.isin(m, [6, 7, 8]), 2.67, np.where(np.isin(m, [12, 1, 2]), .7, 1.0))
        w[:, cat == "여름가전"] *= season[:, None]
        ramp = np.clip((d - day(2026, 3, 1)) / (day(2026, 8, 31) - day(2026, 3, 1)), 0, 1)
        w[:, cat == "뷰티"] *= (1 + .62 * ramp)[:, None]
        w[:, cat == "홈리빙"] *= (1 - .25 * ramp)[:, None]
        i = products.index[products["product_id"] == "P0085"][0]
        w[d >= day(2026, 6, 1), i] *= .43
    return w


def make_orders(rng, customers, ch, products, ph, on=True):
    n = c.N_ORDERS
    odays = np.sort(rng.choice(c.DAYS, n, p=daily_weights(rng, on)))

    # 고객: 그날 가입해 있고 아직 떠나지 않은 사람 중에서 성향에 비례해 고른다.
    signup, leave, prop = (ch[k].to_numpy() for k in ("signup_day", "leave_day", "propensity"))
    cust = np.empty(n, int)
    for t in np.unique(odays):
        slots = np.flatnonzero(odays == t)
        p = prop * (signup <= t) * (leave > t) * np.where((t - signup >= 0) & (t - signup < 14), 7, 1)
        cust[slots] = rng.choice(len(ch), len(slots), p=p / p.sum())
    first = ~pd.Series(cust).duplicated().to_numpy()

    # 상품: 주문마다 서로 다른 상품을 가중치에 비례해 뽑는다.
    lam = np.where(first, .36, .72 if on else .36) * ch["basket"].to_numpy()[cust]
    k = 1 + np.minimum(rng.poisson(lam), 5)
    with np.errstate(divide="ignore"):
        score = np.log(product_weights(rng, products, ph, on)[odays]) + rng.gumbel(size=(n, len(products)))
    top = np.argsort(-score, axis=1)[:, :6]
    line_order = np.repeat(np.arange(n), k)
    line_no = np.concatenate([np.arange(x) for x in k])
    prod = top[line_order, line_no]
    ld = odays[line_order]

    price = products["price"].to_numpy()[prod]
    raise_day = ph["raise_day"].to_numpy()[prod]
    unit = np.where((raise_day > 0) & (ld < raise_day), ph["old_price"].to_numpy()[prod], price)
    m = len(prod)
    qty = rng.choice([1, 2, 3, 4], m, p=[.86, .10, .03, .01])
    promo = np.zeros(m, bool)
    if on:
        for a, b, _ in PROMOS:
            promo |= _in(ld, a, b)
    rate = np.where(promo, (rng.random(m) < .72) * rng.choice([.1, .15, .2, .3], m, p=[.3, .3, .25, .15]),
                    (rng.random(m) < .12) * rng.choice([.05, .1], m))
    discount = (np.floor(unit * qty * rate / 10) * 10).astype(int)

    pids = products["product_id"].to_numpy()
    items = pd.DataFrame({
        "order_item_id": [f"I{i + 1:06d}" for i in range(m)],
        "order_id": [f"O{i + 1:06d}" for i in line_order],
        "product_id": pids[prod], "quantity": qty, "unit_price": unit, "discount": discount,
    })
    goods = np.bincount(line_order, qty * unit - discount, n).astype(int)
    fee = np.where(goods >= c.FREE_SHIPPING_OVER, 0, c.SHIPPING_FEE)

    # 배송
    ship = rng.choice([0, 1, 2], n, p=[.25, .6, .15])
    transit = rng.choice([1, 2, 3], n, p=[.72, .24, .04])
    has = lambda p: np.bincount(line_order, pids[prod] == p, n) > 0
    p_return = np.full(n, .03)
    if on:
        late = has("P0027") & _in(odays, day(2026, 7, 26), day(2026, 9, 25))
        late |= _in(odays, day(2026, 2, 4), day(2026, 2, 22)) & (rng.random(n) < .30)
        ship = ship + late * rng.choice([2, 3, 4], n, p=[.25, .5, .25])
        p_return[has("P0091") & _in(odays, day(2026, 2, 23), day(2026, 5, 26))] = .12
    u = rng.random(n)
    status = np.where(u < .04, "cancelled", np.where(u < .04 + p_return, "returned", "delivered")).astype(object)
    shipped, delivered = odays + ship, odays + ship + transit
    last = c.DAYS - 1
    alive = status != "cancelled"
    status[alive & (delivered > last)] = "shipped"
    status[alive & (shipped > last)] = "paid"
    to_date = lambda x, ok: pd.Series(T0 + pd.to_timedelta(x, unit="D")).where(ok)

    region = customers["region"].to_numpy()[cust]
    gift = rng.random(n) < .06
    region = np.where(gift, rng.choice(list(c.REGIONS), n), region)
    orders = pd.DataFrame({
        "order_id": [f"O{i + 1:06d}" for i in range(n)],
        "customer_id": customers["customer_id"].to_numpy()[cust],
        "order_date": T0 + pd.to_timedelta(odays, unit="D"),
        "order_status": status,
        "payment_method": rng.choice(["신용카드", "간편결제", "계좌이체", "휴대폰결제"], n, p=[.41, .46, .08, .05]),
        "shipping_region": region,
        "shipped_date": to_date(shipped, alive & (shipped <= last)),
        "delivered_date": to_date(delivered, alive & (delivered <= last)),
        "shipping_fee": fee, "total_amount": goods + fee,
    })
    return orders, items
