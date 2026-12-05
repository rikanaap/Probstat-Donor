"""Rencana pembagian form dalam bahasa awam."""
from calc import config, sampling

PRECISION = {"Cepat (cukup untuk gambaran)": 0.15, "Standar (disarankan)": 0.10, "Teliti (butuh lebih banyak form)": 0.05}
OUTSIDE = "Di luar sesi"


def counts_from_times(timestamps, sessions: dict) -> dict:
    return sampling.count_by_session(timestamps, sessions)


def outside_count(counts: dict) -> int:
    return int(counts.get(OUTSIDE, 0))


def make_plan(counts: dict, precision: str) -> list:
    e = PRECISION[precision]
    rows = []
    for name, total in counts.items():
        if name == OUTSIDE:
            continue  # kedatangan di luar jam sesi tidak dibagi form
        n = sampling.cochran(int(total), e)
        rows.append({"Sesi": name, "Perkiraan donor": int(total), "Form yang dibagikan": n,
                     "Beri form ke setiap donor ke-": sampling.sampling_interval(int(total), n)})
    return rows


def pooled(rows: list, k_items: int) -> dict:
    return sampling.pooled_check(sum(r["Form yang dibagikan"] for r in rows), k_items)


def warnings(rows: list, k_items: int = len(config.ITEMS)) -> list:
    """Peringatan memakai TOTAL form (regresi memakai data gabungan), bukan per sesi."""
    out = []
    p = pooled(rows, k_items)
    if not p["ok"]:
        out.append(f"Total form {p['total']} masih di bawah minimum {p['need']} untuk analisis pengaruh dengan {k_items} pertanyaan. "
                   f"Naikkan ketelitian atau tambah sekitar {p['gap']} form.")
    small = [r["Sesi"] for r in rows if r["Form yang dibagikan"] < config.MIN_GROUP]
    if small:
        out.append("Sesi " + ", ".join(small) + f": kurang dari {config.MIN_GROUP} form. Perbandingan antar sesi kurang bisa dipercaya.")
    return out


def cheapest_precision(counts: dict, k_items: int):
    """Tingkat ketelitian paling hemat yang total formnya memenuhi minimum regresi (None bila tak ada)."""
    for name in PRECISION:
        if pooled(make_plan(counts, name), k_items)["ok"]:
            return name
    return None
