"""Scales after d3-scale: linear (nice ticks), sqrt, band, point, time."""
from __future__ import annotations

import math
from datetime import date, datetime, timedelta


def tick_step(lo: float, hi: float, count: int = 5) -> float:
    span = hi - lo
    if span <= 0 or not math.isfinite(span):
        return 1.0
    raw = span / max(1, count)
    power = 10 ** math.floor(math.log10(raw))
    err = raw / power
    mult = 10 if err >= 7.07 else 5 if err >= 3.16 else 2 if err >= 1.41 else 1
    return mult * power


def nice(lo: float, hi: float, count: int = 5) -> tuple[float, float, float]:
    if lo == hi:
        lo, hi = (lo - 1, hi + 1) if lo != 0 else (0, 1)
    step = tick_step(lo, hi, count)
    for _ in range(3):
        nlo, nhi = math.floor(lo / step) * step, math.ceil(hi / step) * step
        new = tick_step(nlo, nhi, count)
        if new == step:
            break
        step = new
    return math.floor(lo / step) * step, math.ceil(hi / step) * step, step


class Linear:
    """domain -> range. `zero=True` forces the domain to include 0 (rule 9)."""

    def __init__(self, domain, rng, nice_ticks: bool = True, zero: bool = False, count: int = 5):
        lo, hi = float(min(domain)), float(max(domain))
        if zero:
            lo, hi = min(lo, 0.0), max(hi, 0.0)
        self.count = count
        if nice_ticks:
            lo, hi, self.step = nice(lo, hi, count)
        else:
            self.step = tick_step(lo, hi, count)
        self.d0, self.d1 = lo, hi
        self.r0, self.r1 = float(rng[0]), float(rng[1])

    def __call__(self, v: float) -> float:
        span = self.d1 - self.d0 or 1.0
        return self.r0 + (float(v) - self.d0) / span * (self.r1 - self.r0)

    def invert(self, px: float) -> float:
        span = self.r1 - self.r0 or 1.0
        return self.d0 + (px - self.r0) / span * (self.d1 - self.d0)

    def ticks(self) -> list[float]:
        step = self.step
        start = math.ceil(self.d0 / step - 1e-9)
        stop = math.floor(self.d1 / step + 1e-9)
        return [round(i * step, 10) for i in range(start, stop + 1)]

    @property
    def includes_zero(self) -> bool:
        return self.d0 <= 0 <= self.d1


class Sqrt:
    """Area encoding: radius ∝ sqrt(value) so AREA ∝ value (rule 10)."""

    def __init__(self, max_value: float, max_radius: float):
        self.k = max_radius / math.sqrt(max_value) if max_value > 0 else 0.0

    def __call__(self, v: float) -> float:
        return self.k * math.sqrt(max(0.0, float(v)))


class Band:
    def __init__(self, domain, rng, padding_inner: float = 0.2, padding_outer: float = 0.1):
        self.domain = list(domain)
        r0, r1 = float(rng[0]), float(rng[1])
        n = max(1, len(self.domain))
        step = (r1 - r0) / max(1e-9, n - padding_inner + 2 * padding_outer)
        self.step = step
        self.bandwidth = step * (1 - padding_inner)
        self.start = r0 + step * padding_outer
        self._index = {k: i for i, k in enumerate(self.domain)}

    def __call__(self, key) -> float:
        return self.start + self._index[key] * self.step

    def center(self, key) -> float:
        return self(key) + self.bandwidth / 2


class Point:
    def __init__(self, domain, rng, padding: float = 0.5):
        self.domain = list(domain)
        r0, r1 = float(rng[0]), float(rng[1])
        n = len(self.domain)
        self.step = (r1 - r0) / max(1e-9, n - 1 + 2 * padding) if n > 1 else 0
        self.start = r0 + self.step * padding if n > 1 else (r0 + r1) / 2
        self._index = {k: i for i, k in enumerate(self.domain)}

    def __call__(self, key) -> float:
        return self.start + self._index[key] * self.step


def parse_date(v) -> datetime:
    if isinstance(v, datetime):
        return v
    if isinstance(v, date):
        return datetime(v.year, v.month, v.day)
    s = str(v)
    for fmt in ("%Y-%m-%d", "%Y-%m", "%Y"):
        try:
            return datetime.strptime(s, fmt)
        except ValueError:
            continue
    return datetime.fromisoformat(s)


_MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()


class Time:
    """Calendar-aware linear time scale with month/quarter/year ticks."""

    def __init__(self, domain, rng, count: int = 6):
        ds = [parse_date(v) for v in domain]
        self.t0, self.t1 = min(ds), max(ds)
        self.r0, self.r1 = float(rng[0]), float(rng[1])
        self.count = count

    def __call__(self, v) -> float:
        d = parse_date(v)
        span = (self.t1 - self.t0).total_seconds() or 1.0
        return self.r0 + (d - self.t0).total_seconds() / span * (self.r1 - self.r0)

    def ticks(self) -> list[tuple[datetime, str]]:
        days = (self.t1 - self.t0).days
        if days <= 45:
            step = max(1, days // self.count)
            out, d = [], self.t0
            while d <= self.t1:
                out.append((d, f"{_MONTHS[d.month - 1]} {d.day}"))
                d += timedelta(days=step)
            return out
        months_span = (self.t1.year - self.t0.year) * 12 + self.t1.month - self.t0.month
        for every in (1, 2, 3, 6, 12, 24, 60):
            if months_span / every <= self.count:
                break
        out = []
        y, m = self.t0.year, self.t0.month
        if self.t0.day != 1:
            m += 1
        while True:
            if m > 12:
                y, m = y + (m - 1) // 12, (m - 1) % 12 + 1
            d = datetime(y, m, 1)
            if d > self.t1:
                break
            idx = (y * 12 + m - 1)
            if idx % every == 0:
                if every >= 12:
                    label = str(y)
                elif m == 1 or not out:
                    label = f"{_MONTHS[m - 1]} {y}"
                else:
                    label = _MONTHS[m - 1]
                out.append((d, label))
            m += 1
        return out
