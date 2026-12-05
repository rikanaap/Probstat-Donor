"""Model antrean: kedatangan Poisson, layanan eksponensial, c loket (M/M/c, rumus Erlang C)."""
import math
import numpy as np
import pandas as pd
from scipy import stats


def erlang_c(c: int, a: float) -> float:
    """Peluang donor yang datang harus menunggu. a = lambda/mu (beban tawaran, dalam Erlang)."""
    if c <= 0:
        return 1.0
    if a >= c:
        return 1.0
    s, term = 0.0, 1.0
    for k in range(c):  # s = sum_{k<c} a^k/k!
        s += term
        term *= a / (k + 1)  # setelah loop: term = a^c / c!
    last = term * c / (c - a)
    return last / (s + last)


def mmc(lam: float, service_min: float, c: int) -> dict:
    """lam = donor per jam; service_min = menit layanan per donor; c = jumlah loket."""
    mu = 60.0 / service_min
    a, rho = lam / mu, lam / (c * mu)
    if rho >= 1:
        return {"stabil": False, "rho": rho, "a": a, "c": c, "p_wait": 1.0,
                "wq_min": float("inf"), "w_min": float("inf"), "lq": float("inf"), "mu": mu, "lam": lam}
    pw = erlang_c(c, a)
    wq = pw / (c * mu - lam)  # jam
    return {"stabil": True, "rho": rho, "a": a, "c": c, "p_wait": pw, "wq_min": wq * 60,
            "w_min": wq * 60 + service_min, "lq": lam * wq, "mu": mu, "lam": lam}


def p_wait_more_than(lam: float, service_min: float, c: int, t_min: float) -> float:
    """P(waktu tunggu > t menit) = P(wait) * exp(-(c*mu - lam) * t)."""
    m = mmc(lam, service_min, c)
    if not m["stabil"]:
        return 1.0
    return float(m["p_wait"] * math.exp(-(c * m["mu"] - lam) * t_min / 60.0))


def min_servers(lam: float, service_min: float, target_wq_min: float, max_c: int = 60):
    """Loket minimum agar rata-rata waktu tunggu <= target. None jika tidak tercapai sampai max_c."""
    start = max(1, int(math.floor(lam * service_min / 60.0)) + 1)
    for c in range(start, max_c + 1):
        m = mmc(lam, service_min, c)
        if m["stabil"] and m["wq_min"] <= target_wq_min:
            return c
    return None


def hourly_counts(timestamps: pd.Series) -> pd.DataFrame:
    """Jumlah kedatangan per (tanggal, jam), jam kosong diisi 0 dalam rentang jam operasional teramati."""
    ts = pd.to_datetime(timestamps, errors="coerce").dropna()
    if ts.empty:
        return pd.DataFrame(columns=["date", "hour", "n"])
    d = pd.DataFrame({"date": ts.dt.normalize(), "hour": ts.dt.hour})
    g = d.groupby(["date", "hour"]).size()
    idx = pd.MultiIndex.from_product([sorted(d["date"].unique()), range(int(d["hour"].min()), int(d["hour"].max()) + 1)],
                                     names=["date", "hour"])
    return g.reindex(idx, fill_value=0).rename("n").reset_index()


def rate_by_hour(counts: pd.DataFrame) -> pd.DataFrame:
    """Rerata kedatangan per jam (lambda) dan uji dispersi Poisson per jam."""
    rows = []
    for h, g in counts.groupby("hour"):
        x = g["n"].values
        m, n = x.mean(), len(x)
        chi2 = float(((x - m) ** 2).sum() / m) if m > 0 else float("nan")
        rows.append({"Jam": int(h), "lambda (donor/jam)": float(m), "Ragam": float(x.var(ddof=1)) if n > 1 else float("nan"),
                     "Hari": n, "chi2": chi2, "df": n - 1,
                     "p (over-dispersi)": float(stats.chi2.sf(chi2, n - 1)) if n > 1 and m > 0 else float("nan")})
    return pd.DataFrame(rows)


def poisson_check(rates: pd.DataFrame) -> dict:
    """Uji dispersi gabungan: kalau ragam >> rerata, kedatangan lebih 'bergerombol' dari Poisson."""
    r = rates.dropna(subset=["chi2"])
    if r.empty or r["df"].sum() == 0:
        return {"chi2": float("nan"), "df": 0, "p": float("nan"), "index": float("nan")}
    chi2, df = float(r["chi2"].sum()), int(r["df"].sum())
    return {"chi2": chi2, "df": df, "p": float(stats.chi2.sf(chi2, df)), "index": chi2 / df}


def lambda_by_session(rates: pd.DataFrame, sessions: dict) -> dict:
    out = {}
    for name, (s, e) in sessions.items():
        sub = rates[(rates["Jam"] >= s) & (rates["Jam"] < e)]
        if len(sub):
            out[name] = float(sub["lambda (donor/jam)"].mean())
    return out


def p_overload(lam: float, service_min: float, c: int) -> float:
    """P(kedatangan dalam 1 jam > kapasitas c*mu), kedatangan ~ Poisson(lam)."""
    cap = int(c * 60.0 / service_min)
    return float(stats.poisson.sf(cap, lam))


def wait_curve(lam: float, service_min: float, c_range) -> pd.DataFrame:
    rows = []
    for c in c_range:
        m = mmc(lam, service_min, c)
        rows.append({"Loket": c, "Rerata tunggu (menit)": m["wq_min"] if m["stabil"] else np.nan,
                     "Utilisasi": min(m["rho"], 9.99), "P(menunggu)": m["p_wait"]})
    return pd.DataFrame(rows)
