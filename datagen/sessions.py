"""방문 세션. 주문마다 구매 완료 세션이 하나씩 있고, 나머지는 구매하지 않은 방문이다."""
import numpy as np
import pandas as pd

from . import config as c


def make_sessions(rng, customers, ch, orders, on=True):
    n, n_buy = c.N_SESSIONS, len(orders)
    n_rest = n - n_buy
    t0 = pd.Timestamp(c.START)
    names = np.array(list(c.CHANNELS))
    share = np.array([v[0] for v in c.CHANNELS.values()])
    power = np.array([v[1] for v in c.CHANNELS.values()]) if on else np.ones(len(names))
    buy_mix = share * power / (share * power).sum()
    rest_mix = np.maximum(share * n - buy_mix * n_buy, 0)
    rest_mix /= rest_mix.sum()

    # 구매 세션: 30%는 최초 유입 경로로 다시 들어온다.
    pos = customers.set_index("customer_id").index.get_indexer(orders["customer_id"])
    own = customers["acquisition_channel"].to_numpy()[pos]
    buy_channel = np.where(rng.random(n_buy) < (.3 if on else 0), own, rng.choice(names, n_buy, p=buy_mix))
    buy_day = (orders["order_date"] - t0).dt.days.to_numpy()

    # 미구매 세션: 방문은 주문보다 완만하게 움직인다.
    w = np.bincount(buy_day, minlength=c.DAYS).astype(float)
    w = pd.Series(w).rolling(7, center=True, min_periods=1).mean().to_numpy() ** .75 * rng.gamma(200, 1 / 200, c.DAYS)
    day = rng.choice(c.DAYS, n_rest, p=w / w.sum())
    viewed = rng.random(n_rest) < .64
    cart = viewed & (rng.random(n_rest) < .17)
    checkout = cart & (rng.random(n_rest) < .33)
    guess = rng.integers(0, len(customers), n_rest)
    member = (rng.random(n_rest) < .42) & (ch["signup_day"].to_numpy()[guess] <= day)
    ids = np.where(member, customers["customer_id"].to_numpy()[guess], None)

    s = pd.DataFrame({
        "customer_id": np.concatenate([orders["customer_id"].to_numpy(), ids]),
        "day": np.concatenate([buy_day, day]),
        "device_type": np.concatenate([rng.choice(["mobile", "desktop", "tablet"], n_buy, p=[.68, .29, .03]),
                                       rng.choice(["mobile", "desktop", "tablet"], n_rest, p=[.77, .20, .03])]),
        "acquisition_channel": np.concatenate([buy_channel, rng.choice(names, n_rest, p=rest_mix)]),
        "viewed_product": np.concatenate([np.ones(n_buy, bool), viewed]),
        "added_to_cart": np.concatenate([np.ones(n_buy, bool), cart]),
        "started_checkout": np.concatenate([np.ones(n_buy, bool), checkout]),
        "completed_purchase": np.concatenate([np.ones(n_buy, bool), np.zeros(n_rest, bool)]),
        "order_id": np.concatenate([orders["order_id"].to_numpy(), np.full(n_rest, None)]),
    })
    s = s.iloc[rng.permutation(n)].sort_values("day", kind="stable").reset_index(drop=True)
    s.insert(0, "session_id", [f"S{i + 1:07d}" for i in range(n)])
    s["session_date"] = t0 + pd.to_timedelta(s.pop("day"), unit="D")
    return s
