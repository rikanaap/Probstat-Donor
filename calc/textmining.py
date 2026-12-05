"""Analisis komentar terbuka: kamus kata kunci sederhana (bukan model bahasa).

Komentar dipecah per klausa agar "petugas ramah, tapi antre lama" menghasilkan
satu klausa positif (keramahan) dan satu klausa negatif (menunggu).
"""
import re
import pandas as pd

THEMES = {  # kunci item -> pola awalan kata (regex)
    "alur": [r"\balur", r"\bprosedur", r"\barah", r"\bpetunjuk", r"\bbingung", r"\bpapan", r"\bdenah"],
    "daftar": [r"\bdaftar", r"\bformulir", r"\bregistrasi", r"\bisi data", r"\bberkas"],
    "tunggu": [r"\bantre", r"\bantri", r"\btunggu", r"\bnunggu", r"\bmenunggu", r"\blama\b", r"\blambat"],
    "ramah": [r"\bramah", r"\bpetugas", r"\bperawat", r"\bsabar", r"\bjudes", r"\bgalak", r"\bsopan", r"\bsenyum", r"\bcuek", r"\bketus"],
    "tusuk": [r"\btusuk", r"\bjarum", r"\bsakit", r"\bnyeri", r"\bmemar", r"\bbengkak", r"\bpenusukan"],
    "ruang": [r"\bruang", r"\bkursi", r"\bac\b", r"\bpanas", r"\bdingin", r"\bsempit", r"\btoilet", r"\bkotor", r"\bsejuk", r"\bbersih"],
    "makanan": [r"\bmakan", r"\bminum", r"\bsnack", r"\broti", r"\bsusu", r"\bteh\b", r"\bkue", r"\bbiskuit", r"\bkonsumsi"],
}
POS_PHRASE = ["tidak sakit", "tidak lama", "tidak antre", "tidak ribet", "tidak bingung", "tidak panas"]
NEG_PHRASE = ["tidak ramah", "tidak nyaman", "kurang ramah", "kurang nyaman", "tidak jelas", "tidak enak", "kurang bersih"]
POS_WORD = ["cepat", "ramah", "bagus", "baik", "nyaman", "bersih", "enak", "mudah", "jelas", "sabar", "puas", "senang",
            "lancar", "profesional", "sejuk", "lengkap", "sopan", "terima kasih", "mantap", "rapi"]
NEG_WORD = ["lama", "lambat", "kurang", "buruk", "jelek", "sakit", "judes", "galak", "bingung", "panas", "sempit",
            "kotor", "ribet", "susah", "kecewa", "lelet", "berbelit", "penuh", "habis", "pegal", "bengkak", "memar",
            "cuek", "ketus", "panjang", "berantakan"]
SPLIT = re.compile(r"[.!?;\n,]|\btapi\b|\btetapi\b|\bnamun\b|\bsayangnya\b")


def _count(text: str, phrases, words) -> int:
    return sum(text.count(p) for p in phrases) + sum(len(re.findall(rf"\b{w}", text)) for w in words)


def clause_sentiment(clause: str) -> str:
    c = clause.lower()
    pos = sum(c.count(p) for p in POS_PHRASE)
    neg = sum(c.count(p) for p in NEG_PHRASE)
    for p in POS_PHRASE + NEG_PHRASE:
        c = c.replace(p, " ")
    pos += sum(len(re.findall(rf"\b{w}", c)) for w in POS_WORD)
    neg += sum(len(re.findall(rf"\b{w}", c)) for w in NEG_WORD)
    return "Positif" if pos > neg else "Negatif" if neg > pos else "Netral"


def analyze(comments: pd.Series) -> pd.DataFrame:
    """Satu baris per (klausa, tema). Klausa tanpa tema diberi tema 'lainnya'."""
    rows = []
    for i, text in comments.dropna().astype(str).items():
        for clause in SPLIT.split(text.lower()):
            clause = clause.strip()
            if len(clause) < 3:
                continue
            hits = [k for k, pats in THEMES.items() if any(re.search(p, clause) for p in pats)] or ["lainnya"]
            s = clause_sentiment(clause)
            rows += [{"id": i, "klausa": clause, "tema": t, "sentimen": s} for t in hits]
    return pd.DataFrame(rows, columns=["id", "klausa", "tema", "sentimen"])


def theme_summary(parsed: pd.DataFrame) -> pd.DataFrame:
    if parsed.empty:
        return pd.DataFrame(columns=["tema", "Positif", "Negatif", "Netral", "Total", "% negatif"])
    t = pd.crosstab(parsed["tema"], parsed["sentimen"]).reindex(columns=["Positif", "Negatif", "Netral"], fill_value=0)
    t["Total"] = t.sum(axis=1)
    t["% negatif"] = t["Negatif"] / t["Total"]
    return t.reset_index().sort_values("Negatif", ascending=False).reset_index(drop=True)
