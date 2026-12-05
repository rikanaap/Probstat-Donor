"""Laporan satu klik: kumpulkan bagian-bagian hasil, lalu ekspor ke Excel atau PDF."""
from io import BytesIO
import pandas as pd
from calc import config
from . import insights, segments, voices

CAVEATS = [
    "Hubungan antara layanan dan niat kembali bersifat korelasional. Simulasi 'kalau layanan naik' bukan bukti sebab-akibat.",
    "Yang diukur adalah NIAT kembali, bukan kedatangan nyata. Gunakan data kembali_nyata bila tersedia untuk menyesuaikan.",
    "Ukuran sampel kecil menghasilkan selang keyakinan lebar. Baca rentang, bukan hanya angka tengah.",
    "Analisis komentar memakai kamus kata kunci sederhana. Anggap sebagai petunjuk, bukan hasil pasti.",
]


def _pct(x):
    return f"{x:.0%}" if x == x else "-"


def sections(df: pd.DataFrame, items: dict, rep: dict, sim: dict = None, queue: dict = None) -> list:
    """Daftar (judul, isi). Isi berupa list[str] (paragraf) atau DataFrame."""
    out = []
    top, (ql, qt) = rep["top"], rep["quality"]
    ses, diag = rep["sessions"], rep["diag"]
    summary = [f"Jumlah responden: {len(df)}. Kualitas data: {ql}. {qt}",
               "Prioritas perbaikan: " + "; ".join(f"{p['item']} (nilai {p['skor']}/5)" for p in top) + ".",
               (f"Sesi {ses['rendah']} paling kurang memuaskan dan {ses['tinggi']} paling baik (perbedaan nyata secara statistik)."
                if ses["nyata"] else "Kepuasan antar sesi relatif sama."),
               f"Model regresi menjelaskan {diag['r2']:.0%} variasi niat kembali (R2 = {diag['r2']:.2f}, n = {diag['n']})."]
    if diag["max_vif"] > 5:
        summary.append(f"Perhatian: VIF tertinggi {diag['max_vif']:.1f}. Antar pertanyaan saling berkorelasi kuat, koefisien kurang stabil.")
    out.append(("Ringkasan", summary))

    scores = rep["scores"].rename("Nilai (1-5)").reset_index().rename(columns={"index": "Layanan"})
    scores.columns = ["Layanan", "Nilai (1-5)"]
    scores["Status"] = scores["Nilai (1-5)"].map(lambda v: insights.level(v)[0])
    out.append(("Nilai tiap layanan", scores))
    out.append(("Model: pengaruh tiap layanan terhadap niat kembali", diag["table"].reset_index().rename(columns={"index": "Layanan"})))

    pair = ses["pairwise"]
    out.append(("Perbandingan antar sesi (kepuasan)", pd.Series(ses["skor"], name="Kepuasan (1-5)").rename_axis("Sesi").reset_index()))
    if len(pair):
        out.append(("Uji berpasangan antar sesi (Mann-Whitney, koreksi Holm)", pair))
    bs = insights.bayes_by_session(df).drop(columns="_k")
    out.append(("Proporsi niat kembali per sesi (Bayesian vs Wilson)", bs))

    for col, name in segments.available(df).items():
        if col == config.SESSION_COL:
            continue
        s = segments.summarize(df, col)
        out.append((f"Segmen: {name}", s["table"]))
    if segments.has_behavior(df):
        b = segments.behavior_report(df)
        r = b["rates"]
        out.append(("Niat vs perilaku nyata", [
            f"Dari donor berniat kembali (nilai >= {config.THRESHOLD}), {_pct(r['rate_hi'])} benar-benar kembali; "
            f"dari yang tidak berniat, {_pct(r['rate_lo'])}. Odds ratio per poin niat: {b['logit']['or']:.2f} (AUC {b['logit']['auc']:.2f})."]))
        out.append(("Persentase kembali per tingkat niat", b["table"]))
    if voices.has_comments(df):
        c = voices.comment_report(df, items)
        out.append(("Tema komentar terbuka", c["summary"][["Layanan", "Positif", "Negatif", "Netral", "Total", "% negatif", "Nilai survei"]]))
    if voices.has_trend(df):
        t = voices.trend_report(df, items)
        out.append(("Rerata per periode", t["means"].reset_index()))
        out.append(("Uji tren (Spearman)", t["test"]))
    if sim:
        bs_, n = sim["boot"], sim["total"]
        lo, hi = bs_["ci_extra"]
        out.append(("Simulasi perbaikan layanan", [
            f"Layanan diperbaiki: {', '.join(items[k] for k in sim['improve'])}; naik {sim['step']} poin; N = {n} donor; "
            f"model {'ordered logit' if sim['model'] == 'ordinal' else 'regresi linear'}; konversi niat ke kedatangan {sim['conversion']:.0%}.",
            f"Perkiraan tambahan donor kembali: {sim['donor_tambahan']:.0f} (selang 95% bootstrap: {lo:.0f} sampai {hi:.0f}). "
            f"Peluang tambahan > 0: {bs_['prob_positive']:.0%}."]))
        out.append(("Sensitivitas: tambahan donor jika satu layanan naik", sim["sens"][["Layanan", "extra_donors"]].rename(columns={"extra_donors": "Tambahan donor"})))
    if queue:
        out.append(("Model antrean (M/M/c)", queue["lines"]))
        if "table" in queue:
            out.append(("Rerata tunggu menurut jumlah loket", queue["table"]))
    out.append(("Catatan metodologi", CAVEATS))
    return out


def to_excel(secs: list, df: pd.DataFrame) -> bytes:
    buf = BytesIO()
    with pd.ExcelWriter(buf, engine="openpyxl") as xw:
        text = [(t, p) for t, c in secs if isinstance(c, list) for p in c]
        pd.DataFrame(text, columns=["Bagian", "Isi"]).to_excel(xw, sheet_name="Ringkasan", index=False)
        used = {"Ringkasan"}
        for title, c in secs:
            if isinstance(c, list):
                continue
            name = "".join(ch for ch in title if ch not in "[]:*?/\\")[:28].strip()
            while name in used:
                name = name[:26] + "_2"
            used.add(name)
            c.to_excel(xw, sheet_name=name, index=False)
        df.to_excel(xw, sheet_name="Data bersih", index=False)
        for ws in xw.book.worksheets:
            for col in ws.columns:
                ws.column_dimensions[col[0].column_letter].width = min(60, max(10, max(len(str(x.value or "")) for x in col[:40]) + 2))
    return buf.getvalue()


def _ascii(s) -> str:
    """Font bawaan PDF hanya latin-1: ganti simbol yang tidak ada."""
    rep = {"≥": ">=", "≤": "<=", "–": "-", "—": "-", "²": "2", "β": "beta", "ε": "eps", "’": "'", "“": '"', "”": '"'}
    s = str(s)
    for a, b in rep.items():
        s = s.replace(a, b)
    return s.encode("latin-1", "replace").decode("latin-1")


def _fmt(v):
    if isinstance(v, float):
        return "-" if v != v else f"{v:.3f}" if abs(v) < 10 else f"{v:.1f}"
    return _ascii(v)


def to_pdf(secs: list, title: str = "Laporan Donor Kembali") -> bytes:
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.lib.units import cm
    from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

    ss = getSampleStyleSheet()
    cell = ss["BodyText"].clone("cell", fontSize=7.5, leading=9)
    buf = BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4, leftMargin=1.6 * cm, rightMargin=1.6 * cm, topMargin=1.6 * cm, bottomMargin=1.6 * cm)
    story = [Paragraph(_ascii(title), ss["Title"]), Spacer(1, 6)]
    width = A4[0] - 3.2 * cm
    for head, c in secs:
        story.append(Paragraph(_ascii(head), ss["Heading3"]))
        if isinstance(c, list):
            story += [Paragraph("- " + _ascii(p), ss["BodyText"]) for p in c]
        else:
            data = [[Paragraph(f"<b>{_ascii(h)}</b>", cell) for h in c.columns]] + \
                   [[Paragraph(_fmt(v), cell) for v in row] for row in c.itertuples(index=False)]
            t = Table(data, colWidths=[width / len(c.columns)] * len(c.columns), repeatRows=1)
            t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#EAF3F2")),
                                   ("GRID", (0, 0), (-1, -1), .25, colors.HexColor("#9CA3AF")),
                                   ("VALIGN", (0, 0), (-1, -1), "TOP")]))
            story.append(t)
        story.append(Spacer(1, 8))
    doc.build(story)
    return buf.getvalue()
