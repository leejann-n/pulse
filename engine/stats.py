"""변화를 찾는 통계 함수. 상품이나 상황에 대한 지식은 없다."""
import numpy as np


def _ll(k, n):
    with np.errstate(divide="ignore", invalid="ignore"):
        p = np.where(n > 0, k / np.maximum(n, 1e-9), 0)
        return np.where(k > 0, k * np.log(p), 0) + np.where(n - k > 0, (n - k) * np.log1p(-p), 0)


def burst(hits, total, prior, lengths, prior_weight=20):
    """비율이 평소보다 높은 구간을 찾는다. (점수, 시작, 끝, 안쪽 비율, 바깥 비율). 끝은 포함하지 않는다."""
    ch, ct = np.concatenate([[0], np.cumsum(hits)]), np.concatenate([[0], np.cumsum(total)])
    best = (0, 0, 0, 0, 0)
    for size in lengths:
        a = np.arange(0, len(hits) - size + 1)
        k, n = ch[a + size] - ch[a], ct[a + size] - ct[a]
        p0 = (ch[-1] - k + prior * prior_weight) / (ct[-1] - n + prior_weight)
        p1 = k / np.maximum(n, 1)
        score = np.where(p1 > p0, _ll(k, n) - k * np.log(p0) - (n - k) * np.log1p(-p0), 0)
        j = int(score.argmax())
        if score[j] > best[0]:
            best = (float(score[j]), j, j + size, float(p1[j]), float(p0[j]))
    return best


def step(part, whole, margin):
    """part/whole 비율이 한 번 꺾여 끝까지 이어지는 지점. (점수, 지점, 이전 비율, 이후 비율)"""
    ck, cn = np.cumsum(part), np.cumsum(whole)
    t = np.arange(margin, len(part) - margin)
    if len(t) == 0:
        return 0, 0, 0, 0
    k1, n1 = ck[t - 1], cn[t - 1]
    k2, n2 = ck[-1] - k1, cn[-1] - n1
    score = _ll(k1, n1) + _ll(k2, n2) - _ll(ck[-1], cn[-1])
    j = int(np.nanargmax(score))
    return float(score[j]), int(t[j]), float(k1[j] / max(n1[j], 1)), float(k2[j] / max(n2[j], 1))


def z_two(k1, n1, k2, n2):
    if min(n1, n2) == 0:
        return 0.0
    p = (k1 + k2) / (n1 + n2)
    se = np.sqrt(max(p * (1 - p), 1e-9) * (1 / n1 + 1 / n2))
    return float((k1 / n1 - k2 / n2) / se)
