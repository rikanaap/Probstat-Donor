"""Validasi dan pembersihan data survei."""
import numpy as np
import pandas as pd
from calc.config import ITEMS, SATISFACTION, OUTCOME, SESSION_COL, REQUIRED_BASE, RESERVED, OPTIONAL_COLS

MIN_ROWS = 10
_YES = {"baru", "ya", "y", "1", "true", "pertama", "pemula"}
_NO = {"ulang", "tidak", "t", "n", "0", "false", "lama", "berulang", "rutin"}


def label_of(key: str) -> str:
    return ITEMS.get(key, str(key).replace("_", " ").capitalize())


def detect_items(raw: pd.DataFrame) -> list:
    """Kolom pertanyaan = kolom non-cadangan yang (hampir seluruhnya) berisi angka 1-5."""
    found = []
    for c in raw.columns:
        if c in RESERVED:
            continue
        v = pd.to_numeric(raw[c], errors="coerce")
        if v.notna().mean() >= 0.8 and v.dropna().between(1, 5).mean() >= 0.8:
            found.append(c)
    return found


def _norm_new(x):
    s = str(x).strip().lower()
    return "Baru" if s in _YES else "Ulang" if s in _NO else np.nan


def _norm_sex(x):
    s = str(x).strip().lower()
    return "Laki-laki" if s in {"l", "lk", "laki-laki", "laki", "pria", "m", "male"} else \
           "Perempuan" if s in {"p", "pr", "perempuan", "wanita", "f", "female"} else np.nan


def _blood(x):
    s = str(x).strip().upper().replace("+", "").replace("-", "").replace(" ", "")
    return s if s in {"A", "B", "AB", "O"} else np.nan


def _age_group(df: pd.DataFrame) -> pd.Series:
    age = pd.to_numeric(df["usia"], errors="coerce")
    return pd.cut(age, [0, 24, 34, 44, 200], labels=["<25", "25-34", "35-44", "45+"]).astype("object")


def prepare(raw: pd.DataFrame) -> tuple:
    """Validasi + bersihkan dalam satu langkah.

    Baris bermasalah dibuang (dan dilaporkan), bukan menolak seluruh file.
    Mengembalikan (df_bersih, items {kunci: label}, catatan, galat).
    """
    notes, errors = [], []
    raw = raw.copy()
    raw.columns = [str(c).strip().lower() for c in raw.columns]
    errors += [f"Kolom '{c}' tidak ditemukan." for c in REQUIRED_BASE if c not in raw.columns]
    items = detect_items(raw) if not errors else []
    if not errors and len(items) < 2:
        errors.append("Butuh minimal 2 kolom pertanyaan berisi angka 1-5 (selain sesi, kepuasan, niat_kembali).")
    if errors:
        return None, {}, notes, errors

    df = raw.copy()
    num = [*items, SATISFACTION, OUTCOME]
    for c in num:
        df[c] = pd.to_numeric(df[c], errors="coerce")
    df[SESSION_COL] = df[SESSION_COL].astype(str).str.strip().replace({"nan": np.nan, "": np.nan})
    ok = df[num].notna().all(axis=1) & df[num].apply(lambda s: s.between(1, 5)).all(axis=1) & df[SESSION_COL].notna()
    dropped = int((~ok).sum())
    df = df[ok].reset_index(drop=True)
    if dropped:
        notes.append(f"{dropped} baris dibuang karena ada sel kosong, bukan angka 1-5, atau sesi kosong.")
    if len(df) < MIN_ROWS:
        return None, {}, notes, [f"Hanya {len(df)} baris valid. Minimal {MIN_ROWS} baris untuk dianalisis."]
    if df[SESSION_COL].nunique() > 6:
        notes.append(f"Kolom 'sesi' berisi {df[SESSION_COL].nunique()} nilai berbeda. Pastikan itu memang nama sesi.")

    if "tanggal" in df.columns:
        d = pd.to_datetime(df["tanggal"], errors="coerce")
        df["tanggal"] = d
        df["periode"] = d.dt.to_period("M").astype(str).where(d.notna())
    if "donor_baru" in df.columns:
        df["donor_baru"] = df["donor_baru"].map(_norm_new)
    if "jenis_kelamin" in df.columns:
        df["jenis_kelamin"] = df["jenis_kelamin"].map(_norm_sex)
    if "gol_darah" in df.columns:
        df["gol_darah"] = df["gol_darah"].map(_blood)
    if "usia" in df.columns:
        df["usia"] = pd.to_numeric(df["usia"], errors="coerce")
        df["usia_kelompok"] = _age_group(df)
    if "kembali_nyata" in df.columns:
        k = pd.to_numeric(df["kembali_nyata"], errors="coerce")
        df["kembali_nyata"] = k.where(k.isin([0, 1]))
    if "hari_kembali" in df.columns:
        df["hari_kembali"] = pd.to_numeric(df["hari_kembali"], errors="coerce")
    extra = [c for c in OPTIONAL_COLS if c in df.columns]
    if extra:
        notes.append("Kolom opsional terdeteksi: " + ", ".join(extra) + ".")
    return df, {k: label_of(k) for k in items}, notes, []


def template() -> pd.DataFrame:
    return pd.DataFrame([{"sesi": "Pagi", **{k: 4 for k in ITEMS}, SATISFACTION: 4, OUTCOME: 4}])


def read_table(file) -> pd.DataFrame:
    """Baca file unggahan Excel (.xlsx) atau CSV."""
    return pd.read_excel(file) if file.name.lower().endswith((".xlsx", ".xls")) else pd.read_csv(file)
