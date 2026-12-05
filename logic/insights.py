"""Menerjemahkan hasil hitung menjadi temuan yang mudah dibaca. `items` = {kunci: label}."""
import pandas as pd
from calc import comparison, config, regression, reliability


def data_quality(df: pd.DataFrame, items: dict) -> tuple:
    n = len(df)
    consistent = reliability.cronbach_alpha(df[list(items)]) >= 0.6
    if n < 30:
        return "Kurang", f"Baru {n} jawaban. Kumpulkan lebih banyak sebelum mengambil keputusan."
    if not consistent:
        return "Perlu dicek", "Jawaban antar pertanyaan kurang sejalan. Cek apakah form diisi dengan sungguh-sungguh."
    if n < 100:
        return "Cukup", f"{n} jawaban. Cukup untuk gambaran awal."
    return "Baik", f"{n} jawaban. Cukup untuk dipakai sebagai dasar keputusan."


def consistency(df: pd.DataFrame, items: dict) -> pd.DataFrame:
    """Alpha Cronbach per pertanyaan jika dihapus + korelasi item-total (terkoreksi)."""
    t = reliability.item_total(df[list(items)])
    t["Item"] = t["Item"].map(items)
    return t


def item_scores(df: pd.DataFrame, items: dict) -> pd.Series:
    return df[list(items)].mean().rename(index=items).round(2)


def priorities(df: pd.DataFrame, items: dict, top: int = 3) -> list:
    pm = regression.priority_map(df, list(items), config.OUTCOME)
    pm["urgensi"] = pm["Pengaruh (beta)"].clip(lower=0) * (5 - pm["Kinerja (rerata)"])
    best = pm.sort_values("urgensi", ascending=False).head(top)
    return [{"key": k, "item": items[k], "skor": round(float(r["Kinerja (rerata)"]), 1)} for k, r in best.iterrows()]


def session_summary(df: pd.DataFrame) -> dict:
    m = df.groupby(config.SESSION_COL)[config.SATISFACTION].mean()
    multi = df[config.SESSION_COL].nunique() > 1
    k = comparison.kruskal(df, config.SATISFACTION, config.SESSION_COL) if multi else {"p": float("nan")}
    real = bool(multi and k["p"] < 0.05)
    pair = comparison.pairwise(df, config.SATISFACTION, config.SESSION_COL) if multi else pd.DataFrame()
    return {"rendah": m.idxmin(), "tinggi": m.idxmax(), "nyata": real, "skor": m.round(1).to_dict(),
            "p_kruskal": float(k["p"]), "pairwise": pair}


def level(score: float) -> tuple:
    """Status skor: (teks, warna markdown Streamlit)."""
    if score >= 4:
        return "Baik", "green"
    return ("Cukup", "orange") if score >= 3.5 else ("Perlu perbaikan", "red")


def bayes_by_session(df: pd.DataFrame, a: float = 1.0, b: float = 1.0) -> pd.DataFrame:
    """Proporsi niat kembali per sesi: posterior Beta-Binomial vs selang Wilson."""
    from calc import bayes
    rows = []
    for s, d in df.groupby(config.SESSION_COL):
        k, n = int((d[config.OUTCOME] >= config.THRESHOLD).sum()), len(d)
        post, (wl, wh) = bayes.beta_posterior(k, n, a, b), bayes.wilson(k, n)
        rows.append({"Sesi": s, "n": n, "Teramati": k / n, "Posterior (rerata)": post["mean"],
                     "Kredibel bawah 95%": post["lo"], "Kredibel atas 95%": post["hi"],
                     "Wilson bawah 95%": wl, "Wilson atas 95%": wh, "_k": k})
    return pd.DataFrame(rows)


def session_beats(df: pd.DataFrame, s1: str, s2: str, a: float = 1.0, b: float = 1.0) -> float:
    """P(proporsi niat kembali sesi s1 > sesi s2) dari dua posterior."""
    from calc import bayes
    g = {s: ((d[config.OUTCOME] >= config.THRESHOLD).sum(), len(d)) for s, d in df.groupby(config.SESSION_COL)}
    return bayes.prob_greater(int(g[s1][0]), g[s1][1], int(g[s2][0]), g[s2][1], a, b)
