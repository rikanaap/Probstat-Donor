"""Generator data SIMULASI untuk demo. Bukan data nyata."""
import numpy as np
import pandas as pd
from calc.config import ITEMS, SATISFACTION, OUTCOME

TRUE_WEIGHTS = {"alur": .10, "daftar": .10, "tunggu": .30, "ramah": .25,
                "tusuk": .15, "ruang": .05, "makanan": .05}
SESSION_MEAN = {"Pagi": 3.9, "Siang": 3.3, "Sore": 3.6}

POS = {"alur": ["Alurnya jelas", "Mudah ikut petunjuknya"], "daftar": ["Pendaftaran cepat", "Formulirnya mudah diisi"],
       "tunggu": ["Tidak antre lama", "Prosesnya cepat"], "ramah": ["Petugas ramah", "Perawatnya sabar dan sopan"],
       "tusuk": ["Penusukan tidak sakit", "Jarumnya tidak nyeri"], "ruang": ["Ruang istirahat nyaman", "Ruangannya bersih dan sejuk"],
       "makanan": ["Makanannya enak", "Snack dan minumannya lengkap"]}
NEG = {"alur": ["Alurnya bingung", "Tidak ada petunjuk yang jelas"], "daftar": ["Pendaftaran lama", "Formulirnya ribet"],
       "tunggu": ["Antre lama sekali", "Menunggu terlalu lama"], "ramah": ["Petugas judes", "Petugasnya kurang ramah"],
       "tusuk": ["Penusukan sakit", "Bekas jarum bengkak"], "ruang": ["Ruang istirahat panas", "Kursinya kurang nyaman"],
       "makanan": ["Makanannya kurang enak", "Minumannya habis"]}


def generate(n_per_session: dict, seed: int = 42, extras: bool = True) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    frames = []
    for s, n in n_per_session.items():
        base = SESSION_MEAN.get(s, 3.6)
        lat = rng.normal(0, 0.6, n)
        d = {"sesi": [s] * n}
        for k in ITEMS:
            m = base - (0.4 if (k == "tunggu" and s == "Siang") else 0)
            d[k] = np.clip(np.round(m + lat + rng.normal(0, 0.7, n)), 1, 5)
        x = sum(TRUE_WEIGHTS[k] * np.array(d[k]) for k in ITEMS)
        d[SATISFACTION] = np.clip(np.round(0.3 + 0.9 * x + rng.normal(0, 0.5, n)), 1, 5)
        d[OUTCOME] = np.clip(np.round(0.2 + 0.9 * x + rng.normal(0, 0.6, n)), 1, 5)
        frames.append(pd.DataFrame(d))
    df = pd.concat(frames, ignore_index=True)
    return add_extras(df, seed + 1) if extras else df


def add_extras(df: pd.DataFrame, seed: int = 43) -> pd.DataFrame:
    """Kolom opsional (demografi, tanggal, komentar, perilaku nyata). Memakai RNG terpisah."""
    rng = np.random.default_rng(seed)
    n = len(df)
    df = df.copy()
    df["tanggal"] = pd.Timestamp("2025-01-06") + pd.to_timedelta(rng.integers(0, 90, n), "D")
    month = ((df["tanggal"] - df["tanggal"].min()).dt.days // 30).values
    df["donor_baru"] = np.where(rng.random(n) < 0.35, "Baru", "Ulang")
    # donor baru cenderung kurang berniat kembali; layanan menunggu membaik perlahan dari bulan ke bulan
    df.loc[(df["donor_baru"] == "Baru") & (rng.random(n) < 0.35), OUTCOME] -= 1
    df.loc[rng.random(n) < 0.10 * month, "tunggu"] += 1
    df.loc[rng.random(n) < 0.05 * month, OUTCOME] += 1
    for c in ("tunggu", OUTCOME):
        df[c] = df[c].clip(1, 5)
    df["usia"] = np.clip(np.round(rng.normal(30, 9, n)), 17, 60).astype(int)
    df["jenis_kelamin"] = rng.choice(["Laki-laki", "Perempuan"], n, p=[.68, .32])
    df["gol_darah"] = rng.choice(["O", "A", "B", "AB"], n, p=[.40, .27, .26, .07])

    comments = []
    keys = list(ITEMS)
    for i in range(n):
        if rng.random() < 0.3:
            comments.append("")
            continue
        vals = df.loc[i, keys].astype(float)
        parts = []
        if vals.min() <= 3:
            parts.append(rng.choice(NEG[vals.idxmin()]))
        if vals.max() >= 4:
            parts.append(rng.choice(POS[vals.idxmax()]))
        comments.append(", tapi ".join(parts) if len(parts) == 2 and rng.random() < .5 else ". ".join(parts) or "Cukup baik")
    df["komentar"] = comments

    p_back = np.select([df[OUTCOME] >= 5, df[OUTCOME] == 4, df[OUTCOME] == 3, df[OUTCOME] == 2], [.75, .55, .30, .15], .05)
    back = rng.random(n) < p_back
    df["kembali_nyata"] = back.astype(int)
    df["hari_kembali"] = np.where(back, np.clip(np.round(rng.gamma(6, 15, n)) + 50, 56, 240), np.nan)
    return df


def generate_arrivals(days: int = 14, per_day: int = 120, seed: int = 1) -> pd.Series:
    rng = np.random.default_rng(seed)
    n = days * per_day
    hours = rng.choice(np.arange(6, 20), size=n,
                       p=np.array([2, 5, 8, 7, 5, 4, 5, 6, 5, 4, 3, 2, 1, 1]) / 58)
    day = rng.integers(0, days, size=n)
    ts = pd.Timestamp("2025-01-06") + pd.to_timedelta(day, "D") + pd.to_timedelta(hours, "h") \
        + pd.to_timedelta(rng.integers(0, 60, size=n), "m")
    return pd.Series(ts)


def sample_xlsx(n_per_session: int = 90) -> bytes:
    """Contoh data survei sintetis (Excel) untuk diunduh dan dicoba."""
    from io import BytesIO
    buf = BytesIO()
    generate({"Pagi": n_per_session, "Siang": n_per_session, "Sore": n_per_session}).to_excel(buf, index=False)
    return buf.getvalue()


def sample_arrivals_xlsx() -> bytes:
    """Contoh catatan jam kedatangan donor (Excel, kolom 'timestamp') untuk diunduh dan dicoba."""
    from io import BytesIO
    buf = BytesIO()
    pd.DataFrame({"timestamp": generate_arrivals()}).to_excel(buf, index=False)
    return buf.getvalue()
