"""Small, dependency-free statistics used by distribution and multivariate types."""
from __future__ import annotations

import math
import random


def quantile(sorted_vals: list[float], q: float) -> float:
    """Linear interpolation (R-7 / numpy default)."""
    if not sorted_vals:
        raise ValueError("quantile of empty list")
    pos = (len(sorted_vals) - 1) * q
    lo = math.floor(pos)
    hi = min(lo + 1, len(sorted_vals) - 1)
    return sorted_vals[lo] + (sorted_vals[hi] - sorted_vals[lo]) * (pos - lo)


def five_number(vals: list[float], whisker: float = 1.5) -> dict:
    """Tukey box: q1, median, q3, whiskers at the most extreme points within 1.5 IQR, outliers."""
    s = sorted(vals)
    q1, med, q3 = quantile(s, 0.25), quantile(s, 0.5), quantile(s, 0.75)
    iqr = q3 - q1
    lo_fence, hi_fence = q1 - whisker * iqr, q3 + whisker * iqr
    inside = [v for v in s if lo_fence <= v <= hi_fence]
    return {
        "min": s[0], "q1": q1, "median": med, "q3": q3, "max": s[-1],
        "lo": inside[0] if inside else q1, "hi": inside[-1] if inside else q3,
        "outliers": [v for v in s if v < lo_fence or v > hi_fence], "n": len(s),
    }


def mean(vals: list[float]) -> float:
    return sum(vals) / len(vals)


def stdev(vals: list[float]) -> float:
    m = mean(vals)
    return math.sqrt(sum((v - m) ** 2 for v in vals) / max(1, len(vals) - 1))


def silverman_bandwidth(vals: list[float]) -> float:
    s = sorted(vals)
    sd = stdev(s)
    iqr = quantile(s, 0.75) - quantile(s, 0.25)
    spread = min(sd, iqr / 1.34) if iqr > 0 else sd
    return 0.9 * (spread or 1.0) * len(s) ** (-0.2)


def kde(vals: list[float], xs: list[float], bandwidth: float | None = None) -> list[float]:
    """Gaussian kernel density; integrates to ~1 over the real line."""
    h = bandwidth or silverman_bandwidth(vals)
    n = len(vals)
    k = 1 / (n * h * math.sqrt(2 * math.pi))
    return [k * sum(math.exp(-0.5 * ((x - v) / h) ** 2) for v in vals) for x in xs]


def linspace(lo: float, hi: float, n: int) -> list[float]:
    if n < 2:
        return [lo]
    step = (hi - lo) / (n - 1)
    return [lo + i * step for i in range(n)]


def histogram(vals: list[float], step: float | None = None, start: float | None = None) -> list[dict]:
    """Equal-width bins (Freedman–Diaconis width rounded to a nice step unless given)."""
    from .scales import tick_step

    s = sorted(vals)
    if step is None:
        iqr = quantile(s, 0.75) - quantile(s, 0.25)
        fd = 2 * iqr * len(s) ** (-1 / 3) if iqr > 0 else (s[-1] - s[0]) / 10 or 1
        target = max(5, min(30, round((s[-1] - s[0]) / fd) if fd else 10))
        step = tick_step(s[0], s[-1], target)
    lo = math.floor((s[0] if start is None else start) / step) * step
    bins, x0 = [], lo
    while x0 <= s[-1] or not bins:
        bins.append({"x0": x0, "x1": x0 + step, "count": 0})
        x0 += step
    for v in s:
        i = min(int((v - lo) // step), len(bins) - 1)
        bins[i]["count"] += 1
    return bins


def pearson(a: list[float], b: list[float]) -> float:
    ma, mb = mean(a), mean(b)
    num = sum((x - ma) * (y - mb) for x, y in zip(a, b))
    den = math.sqrt(sum((x - ma) ** 2 for x in a) * sum((y - mb) ** 2 for y in b))
    return num / den if den else 0.0


def corr_matrix(columns: list[list[float]]) -> list[list[float]]:
    k = len(columns)
    return [[1.0 if i == j else pearson(columns[i], columns[j]) for j in range(k)] for i in range(k)]


def standardize(columns: list[list[float]]) -> list[list[float]]:
    out = []
    for col in columns:
        m, sd = mean(col), stdev(col) or 1.0
        out.append([(v - m) / sd for v in col])
    return out


def pca(columns: list[list[float]], components: int = 2, seed: int = 7) -> dict:
    """PCA on standardized columns via power iteration with deflation.

    Returns scores (rows x components), loadings (vars x components), explained (ratios).
    """
    z = standardize(columns)
    k, n = len(z), len(z[0])
    cov = [[sum(z[i][r] * z[j][r] for r in range(n)) / (n - 1) for j in range(k)] for i in range(k)]
    total = sum(cov[i][i] for i in range(k))
    rng = random.Random(seed)
    vecs, vals = [], []
    m = [row[:] for row in cov]
    for _ in range(components):
        v = [rng.random() + 0.1 for _ in range(k)]
        for _ in range(500):
            w = [sum(m[i][j] * v[j] for j in range(k)) for i in range(k)]
            norm = math.sqrt(sum(x * x for x in w)) or 1.0
            w = [x / norm for x in w]
            if max(abs(w[i] - v[i]) for i in range(k)) < 1e-10:
                v = w
                break
            v = w
        lam = sum(v[i] * sum(m[i][j] * v[j] for j in range(k)) for i in range(k))
        # sign convention: largest-magnitude loading positive (stable output)
        big = max(range(k), key=lambda i: abs(v[i]))
        if v[big] < 0:
            v = [-x for x in v]
        vecs.append(v)
        vals.append(lam)
        m = [[m[i][j] - lam * v[i] * v[j] for j in range(k)] for i in range(k)]
    scores = [[sum(z[i][r] * vecs[c][i] for i in range(k)) for c in range(components)] for r in range(n)]
    loadings = [[vecs[c][i] * math.sqrt(max(vals[c], 0)) for c in range(components)] for i in range(k)]
    return {"scores": scores, "loadings": loadings, "explained": [v / total for v in vals]}


def hexbin(points: list[tuple[float, float]], radius: float) -> list[dict]:
    """Bin pixel-space points into pointy-top hexagons (d3-hexbin layout)."""
    dx = radius * 2 * math.sin(math.pi / 3)
    dy = radius * 1.5
    bins: dict[tuple[int, int], dict] = {}
    for px, py in points:
        pj = round(py / dy)
        pi = round(px / dx - (pj & 1) / 2)
        py1 = py / dy - pj
        if abs(py1) * 3 > 1:
            px1 = px / dx - pi
            pi2 = pi + (-1 if px < (pi + (pj & 1) / 2) * dx else 1) / 2
            pj2 = pj + (-1 if py < pj * dy else 1)
            px2 = px / dx - pi2
            py2 = py / dy - pj2
            if px1 * px1 + py1 * py1 > px2 * px2 + py2 * py2:
                pi, pj = pi2 + (1 if pj & 1 else -1) / 2, pj2
        key = (int(round(pi * 2)), pj)
        b = bins.setdefault(key, {"x": (pi + (pj & 1) / 2) * dx, "y": pj * dy, "count": 0})
        b["count"] += 1
    return list(bins.values())


def hexagon_path(cx: float, cy: float, r: float) -> str:
    from .svg import path_d

    pts = [(cx + r * math.sin(a), cy - r * math.cos(a)) for a in (i * math.pi / 3 for i in range(6))]
    return path_d(pts, close=True)


def hclust(matrix: list[list[float]], labels: list[str]) -> dict:
    """Average-linkage agglomerative clustering on a distance matrix. Returns a nested tree."""
    clusters = {i: {"name": labels[i], "height": 0.0, "members": [i]} for i in range(len(labels))}
    def dist(a, b):
        return sum(matrix[i][j] for i in a["members"] for j in b["members"]) / (len(a["members"]) * len(b["members"]))
    nxt = len(labels)
    while len(clusters) > 1:
        keys = list(clusters)
        best = None
        for x in range(len(keys)):
            for y in range(x + 1, len(keys)):
                d = dist(clusters[keys[x]], clusters[keys[y]])
                if best is None or d < best[0]:
                    best = (d, keys[x], keys[y])
        d, a, b = best
        node = {"height": d, "children": [clusters.pop(a), clusters.pop(b)]}
        node["members"] = node["children"][0]["members"] + node["children"][1]["members"]
        clusters[nxt] = node
        nxt += 1
    return next(iter(clusters.values()))


def seeded(seed: int = 42) -> random.Random:
    """Deterministic RNG: identical spec -> identical file (jitter, force layouts)."""
    return random.Random(seed)
