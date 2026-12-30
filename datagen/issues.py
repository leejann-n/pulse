"""clean 데이터의 복사본에 오류를 넣고, 무엇을 어디에 넣었는지 기록한다."""
import numpy as np
import pandas as pd

from . import config as c
from .scenarios import TARGET_PRODUCTS


def _bad_date(rng, iso):
    y, m, d = iso.split("-")
    return [f"{y}/{int(m)}/{int(d)}", f"{y}.{m}.{d}", f"{y}{m}{d}", "0000-00-00"][rng.integers(4)]


def _corrupt(rng, kind, value):
    if kind == "missing_value":
        return ""
    if kind == "invalid_price":
        return [0, -int(value), int(value) * 100][rng.integers(3)]
    if kind == "invalid_quantity":
        return [0, -1, 999][rng.integers(3)]
    if kind == "bad_date_format":
        return _bad_date(rng, value)
    return value[0] + "9" * (len(value) - 1)  # broken_reference: 존재하지 않는 ID


def inject(rng, tables):
    """입력은 문자열로 바뀐 표다. (raw 표, 기록)을 돌려준다. 한 행에는 오류를 하나만 넣는다."""
    raw = {k: v.copy() for k, v in tables.items()}
    items = tables["order_items"]
    special = set(items.loc[items["product_id"].isin(TARGET_PRODUCTS), "order_id"])
    used, log = {}, []
    for kind, table, col, rate in c.ISSUES:
        df = tables[table]
        ok = np.ones(len(df), bool)
        if "order_id" in df and table != "website_sessions":  # 시나리오와 대조군은 건드리지 않는다
            ok &= ~df["order_id"].isin(special).to_numpy()
        ok[list(used.setdefault(table, set()))] = False
        rows = rng.choice(np.flatnonzero(ok), round(len(df) * rate), replace=False)
        used[table].update(rows.tolist())
        for r in rows:
            old = None if col is None else df.at[r, col]
            new = None if col is None else _corrupt(rng, kind, old)
            if col is not None:
                raw[table][col] = raw[table][col].astype(object) if raw[table][col].dtype != object else raw[table][col]
                raw[table].at[r, col] = new
            log.append({"issue_type": kind, "table": table, "record_id": df.iat[r, 0], "column": col,
                        "original_value": None if old is None else str(old),
                        "corrupted_value": None if new is None else str(new), "_row": int(r)})
        if kind == "duplicate_row":
            raw[table].attrs["dup"] = rows
    for table, df in raw.items():
        dup = df.attrs.pop("dup", None)
        if dup is not None:
            both = pd.concat([df, df.loc[dup]]).sort_index(kind="stable")
            raw[table] = both.reset_index(drop=True)
        index = pd.Series(np.arange(1, len(raw[table]) + 1), index=raw[table].iloc[:, 0])
        last = index[~index.index.duplicated(keep="last")]
        for e in log:
            if e["table"] == table:
                e["row_number"] = int(last[e["record_id"]])  # 헤더를 뺀 raw 파일의 행 번호. 중복은 뒤쪽 행
    for i, e in enumerate(log):
        e.pop("_row")
        e["issue_id"] = f"Q{i + 1:04d}"
    return raw, log
