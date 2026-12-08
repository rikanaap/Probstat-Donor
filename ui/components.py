"""Komponen tampilan yang dipakai ulang."""
import numpy as np
import plotly.graph_objects as go
import streamlit as st

from . import data_panel, nav, theme

TONE_HEX = {"green": "#16A34A", "orange": "#D97706", "red": "#DC2626"}
INK, GREY, SOFT = "#0B0B0C", "#9CA3AF", "#D5D6DB"
TEAL = INK  # nama lama, dipertahankan agar kode lain tetap jalan
PALETTE = [INK, "#8A8A93", "#C4C5CC", "#4B5563", "#B0B3BA"]
_FONT = dict(family="Poppins, Segoe UI, sans-serif", color="#0B0B0C", size=12)
_LAYOUT = dict(plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)", font=_FONT)


def _show(fig, height, top=None):
    if top is None:
        has_top_legend = fig.layout.legend.orientation == "h"
        has_top_annot = any(a.yanchor == "bottom" or (a.y is not None and a.y >= 1) for a in (fig.layout.annotations or ()))
        top = 44 if (has_top_legend or has_top_annot) else 28
    fig.update_layout(height=height, margin=dict(l=0, r=20, t=top, b=0), **_LAYOUT)
    fig.update_xaxes(gridcolor="#EEEEF1", linecolor="#E6E6EA", zeroline=False)
    fig.update_yaxes(gridcolor="#EEEEF1", linecolor="#E6E6EA", zeroline=False)
    st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})


def info(label: str, text: str):
    """Panel penjelasan kecil untuk istilah yang membingungkan."""
    with st.popover(f"ℹ️ {label}"):
        st.markdown(text)


def card(key: str | None = None, parent=None):
    """Kartu abu-abu lembut. Diberi kunci agar CSS bisa menyasarnya (Streamlit tidak memberi penanda lain)."""
    n = st.session_state.get("_card_n", 0)
    st.session_state["_card_n"] = n + 1
    return (parent or st).container(border=True, key=key or f"card_{n}")


def empty_state(title: str, text: str):
    with card():
        st.markdown(f"#### {title}")
        st.write(text)


def header(title: str, caption: str = ""):
    theme.header(title, caption)


def need_data():
    """Ambil (df, items) dari sesi; jika belum ada tampilkan petunjuk dan kembalikan None."""
    df, items = st.session_state.get("data"), st.session_state.get("items")
    if df is None:
        empty_state("Belum ada data survei", "Masukkan hasil survei (atau pakai data contoh) lewat panel **Kelola data**.")
        st.button("Kelola data", type="primary", icon=":material/upload_file:", on_click=data_panel.request, key="need_manage")
        return None
    return df, items


def score_chart(scores, level_fn):
    s = scores.sort_values(ascending=False)
    colors = [TONE_HEX[level_fn(v)[1]] for v in s]
    fig = go.Figure(go.Bar(x=s.values, y=s.index, orientation="h", marker_color=colors,
                           text=[f"{v:.1f}" for v in s.values], textposition="outside"))
    fig.update_layout(xaxis=dict(range=[1, 5.4], title="Nilai (1-5)"), yaxis=dict(autorange="reversed"))
    _show(fig, 60 + 42 * len(s))


def bar_ci(labels, values, lo, hi, title="% niat kembali"):
    """Batang proporsi dengan selang keyakinan."""
    values, lo, hi = map(np.asarray, (values, lo, hi))
    fig = go.Figure(go.Bar(x=list(labels), y=values, marker_color=TEAL,
                           error_y=dict(type="data", symmetric=False, color="#6B7280", array=hi - values, arrayminus=values - lo),
                           text=[f"{v:.0%}" for v in values], cliponaxis=False,
                           textposition=["inside" if v >= .12 else "outside" for v in values], insidetextanchor="start",
                           textfont=dict(color=["#FFFFFF" if v >= .12 else INK for v in values], size=13)))
    fig.update_layout(yaxis=dict(range=[0, 1.1], tickformat=".0%", title=title))
    _show(fig, 300)


def histogram(values, xtitle, ci=None, point=None, bins=30):
    fig = go.Figure(go.Histogram(x=values, nbinsx=bins, marker_color=TEAL, opacity=.85))
    if ci:
        fig.add_vrect(x0=ci[0], x1=ci[1], fillcolor=TEAL, opacity=.12, line_width=0)
    if point is not None:
        fig.add_vline(x=point, line_dash="dash", line_color="#1F2937")
    fig.update_layout(xaxis=dict(title=xtitle), yaxis=dict(title="Frekuensi simulasi"), bargap=.03)
    _show(fig, 280)


def tornado(labels, values, title="Tambahan donor"):
    order = np.argsort(values)
    fig = go.Figure(go.Bar(x=np.asarray(values)[order], y=np.asarray(labels)[order], orientation="h",
                           marker_color=[INK if v >= 0 else "#DC2626" for v in np.asarray(values)[order]],
                           text=[f"{v:+.0f}" for v in np.asarray(values)[order]], textposition="outside"))
    fig.update_layout(xaxis=dict(title=title, zeroline=True))
    _show(fig, 60 + 38 * len(values))


def stacked_bars(df, x, cols, colors, title=""):
    fig = go.Figure([go.Bar(name=c, x=df[x], y=df[c], marker_color=colors[c]) for c in cols])
    fig.update_layout(barmode="stack", yaxis=dict(title=title), legend=dict(orientation="h", y=1.02, yanchor="bottom", x=0, xanchor="left"))
    _show(fig, 320)


def lines(x, series: dict, ytitle="Nilai (1-5)", yrange=(1, 5)):
    fig = go.Figure([go.Scatter(x=list(x), y=list(v), mode="lines+markers", name=k, line=dict(shape="spline", smoothing=.8, color=PALETTE[i % len(PALETTE)], width=3),
                                marker=dict(size=8, color=PALETTE[i % len(PALETTE)])) for i, (k, v) in enumerate(series.items())])
    fig.update_layout(yaxis=dict(title=ytitle, range=list(yrange)), legend=dict(orientation="h", y=1.02, yanchor="bottom", x=0, xanchor="left"))
    _show(fig, 340)


def bars(x, y, ytitle="", color=TEAL, fmt=None, highlight=None):
    cols = [(color if highlight is None or xi == highlight else SOFT) for xi in x]
    fig = go.Figure(go.Bar(x=list(x), y=list(y), marker_color=cols, cliponaxis=False,
                           text=[fmt(v) for v in y] if fmt else None, textposition="outside" if fmt else "none"))
    fig.update_layout(yaxis=dict(title=ytitle))
    _show(fig, 300)


def pfmt(p: float) -> str:
    return "-" if p != p else "< 0,001" if p < 0.001 else f"{p:.3f}".replace(".", ",")


def spark(x, y, ytitle="Nilai (1-5)", yrange=(1, 5), fmt=lambda v: f"{v:.1f}"):
    """Garis halus dengan label nilai di tiap titik, seperti grafik statistik di beranda."""
    fig = go.Figure(go.Scatter(x=list(x), y=list(y), mode="lines+markers+text", text=[fmt(v) for v in y], textposition="top center",
                               cliponaxis=False, line=dict(shape="spline", smoothing=1, color=INK, width=3), marker=dict(size=10, color=INK),
                               textfont=dict(size=12, color=INK)))
    headroom = (yrange[1] - yrange[0]) * 0.1
    fig.update_layout(yaxis=dict(title=ytitle, range=[yrange[0], yrange[1] + headroom]), showlegend=False)
    _show(fig, 280)


# ---------- grafik yang lazim dipakai di Menu Ahli: tiap grafik berpasangan dengan tabelnya ----------
def _vline(fig, x, text, **kw):
    fig.add_vline(x=x, line_dash="dash", line_color="#6B7280", annotation_text=text, annotation_position="top", **kw)


def forest(labels, est, lo, hi, sig=None, ref=None, ref_text="", xtitle="", pct=False):
    """Titik + selang keyakinan (forest plot). Hitam = nyata/dipilih, abu = belum nyata. Urutan sama dengan tabel."""
    labels = list(labels)
    sig = [True] * len(labels) if sig is None else list(sig)
    est, lo, hi = map(np.asarray, (est, lo, hi))
    fig = go.Figure(go.Scatter(x=est, y=labels, mode="markers", marker=dict(size=11, color=[INK if s else GREY for s in sig]),
                               error_x=dict(type="data", symmetric=False, array=hi - est, arrayminus=est - lo, color="#6B7280", thickness=2, width=6),
                               hovertemplate="%{y}: %{x:.3f}<extra></extra>"))
    if ref is not None:
        _vline(fig, ref, ref_text)
    fig.update_layout(xaxis=dict(title=xtitle, tickformat=".0%" if pct else None), yaxis=dict(autorange="reversed"), showlegend=False)
    _show(fig, 90 + 38 * len(labels))


def coef_vif(t):
    """Koefisien regresi + selang 95% (kiri) dan VIF (kanan), baris sama dengan tabel diagnostik."""
    from plotly.subplots import make_subplots
    names = list(t.index)
    fig = make_subplots(rows=1, cols=2, shared_yaxes=True, column_widths=[.68, .32], horizontal_spacing=.04,
                        subplot_titles=("Koefisien (selang 95%)", "VIF"))
    sig = (t["p"] < 0.05).values
    fig.add_trace(go.Scatter(x=t["Koefisien"], y=names, mode="markers", marker=dict(size=11, color=[INK if s else GREY for s in sig]),
                             error_x=dict(type="data", symmetric=False, array=t["Atas 95%"] - t["Koefisien"], arrayminus=t["Koefisien"] - t["Bawah 95%"],
                                          color="#6B7280", thickness=2, width=6), hovertemplate="%{y}: %{x:.3f}<extra></extra>"), 1, 1)
    fig.add_vline(x=0, line_dash="dash", line_color="#6B7280", row=1, col=1)
    fig.add_trace(go.Bar(x=t["VIF"], y=names, orientation="h", marker_color=[("#DC2626" if v > 5 else SOFT) for v in t["VIF"]],
                         text=[f"{v:.1f}" for v in t["VIF"]], textposition="outside", cliponaxis=False), 1, 2)
    fig.add_vline(x=5, line_dash="dash", line_color="#6B7280", row=1, col=2)
    fig.update_xaxes(range=[0, max(6, float(t["VIF"].max()) * 1.3)], row=1, col=2)
    fig.update_yaxes(autorange="reversed")
    fig.update_layout(showlegend=False)
    fig.update_annotations(font_size=12)
    _show(fig, 110 + 38 * len(names))


def reliability(t, alpha_all):
    """Korelasi item-total (kiri, batas 0,3) dan alpha jika dihapus (kanan, garis = alpha keseluruhan)."""
    from plotly.subplots import make_subplots
    names = list(t["Item"])
    r, a = t["r item-total (terkoreksi)"], t["Alpha jika dihapus"]
    fig = make_subplots(rows=1, cols=2, shared_yaxes=True, column_widths=[.5, .5], horizontal_spacing=.04,
                        subplot_titles=("Korelasi item-total (batas 0,3)", f"Alpha jika dihapus (garis = {alpha_all:.2f})"))
    fig.add_trace(go.Bar(x=r, y=names, orientation="h", marker_color=[("#DC2626" if v < .3 else INK) for v in r],
                         text=[f"{v:.2f}" for v in r], textposition="outside", cliponaxis=False), 1, 1)
    fig.add_vline(x=.3, line_dash="dash", line_color="#6B7280", row=1, col=1)
    fig.add_trace(go.Scatter(x=a, y=names, mode="markers+text", text=[f"{v:.2f}" for v in a], textposition="top center",
                             cliponaxis=False, marker=dict(size=11, color=[("#DC2626" if v > alpha_all else INK) for v in a])), 1, 2)
    fig.add_vline(x=alpha_all, line_dash="dash", line_color="#6B7280", row=1, col=2)
    lo = min(float(a.min()), alpha_all) - .02
    fig.update_xaxes(range=[0, max(1.0, float(r.max()) * 1.25)], row=1, col=1)
    fig.update_xaxes(range=[lo, max(float(a.max()), alpha_all) + .02], row=1, col=2)
    fig.update_yaxes(autorange="reversed")
    fig.update_layout(showlegend=False)
    fig.update_annotations(font_size=12)
    _show(fig, 110 + 38 * len(names))


def box_by_group(df, group, value, ytitle="Kepuasan (1-5)", order=None):
    """Sebaran per kelompok (box plot) dengan rerata (berlian) dan titik asli tipis."""
    fig = go.Figure()
    for i, g in enumerate(order or sorted(df[group].unique())):
        v = df.loc[df[group] == g, value]
        fig.add_trace(go.Box(y=v, name=str(g), boxmean=False, marker_color=PALETTE[i % len(PALETTE)], line_color=INK, fillcolor="#E6E6EA",
                             boxpoints="outliers", showlegend=False))
        fig.add_trace(go.Scatter(x=[str(g)], y=[v.mean()], mode="markers+text", text=[f"{v.mean():.2f}"], textposition="middle right",
                                 marker=dict(symbol="diamond", size=11, color=INK), showlegend=False, hoverinfo="skip"))
    fig.update_layout(yaxis=dict(title=ytitle, range=[.8, 5.2]))
    _show(fig, 320)


def beta_density(rows, ref=None):
    """Distribusi posterior Beta(a, b) tiap kelompok. rows = [(nama, a, b)]."""
    from scipy.stats import beta
    x = np.linspace(0, 1, 400)
    fig = go.Figure()
    for i, (name, a, b) in enumerate(rows):
        fig.add_trace(go.Scatter(x=x, y=beta.pdf(x, a, b), mode="lines", name=str(name), line=dict(color=PALETTE[i % len(PALETTE)], width=3)))
    fig.update_layout(xaxis=dict(title="Proporsi donor berniat kembali", tickformat=".0%"), yaxis=dict(title="Kepadatan posterior"),
                      legend=dict(orientation="h", y=1.02, yanchor="bottom", x=0, xanchor="left"))
    _show(fig, 320)


def roc(y, score, auc=None):
    """Kurva ROC: seberapa baik skor niat membedakan donor yang kembali dan tidak."""
    y, s = np.asarray(y, float), np.asarray(score, float)
    thr = np.unique(s)[::-1]
    P, N = (y == 1).sum(), (y == 0).sum()
    tpr = [0.0] + [((s >= t) & (y == 1)).sum() / P for t in thr]
    fpr = [0.0] + [((s >= t) & (y == 0)).sum() / N for t in thr]
    fig = go.Figure([go.Scatter(x=[0, 1], y=[0, 1], mode="lines", line=dict(dash="dash", color=GREY), name="Tebakan acak"),
                     go.Scatter(x=fpr, y=tpr, mode="lines+markers", line=dict(color=INK, width=3), marker=dict(size=7), name=f"Niat (AUC {auc:.2f})" if auc else "Niat")])
    fig.update_layout(xaxis=dict(title="Positif palsu (1 - spesifisitas)", range=[0, 1]), yaxis=dict(title="Sensitivitas", range=[0, 1.02]),
                      legend=dict(orientation="h", y=1.02, yanchor="bottom", x=0, xanchor="left"))
    _show(fig, 320)


def ecdf(values, marks=(60, 90, 120), xtitle="Hari sampai kembali"):
    """Kumulatif: persen donor yang sudah kembali pada hari ke-x. Cocok dengan angka 'kembali dalam 60/90/120 hari'."""
    v = np.sort(np.asarray(values, float))
    y = np.arange(1, len(v) + 1) / len(v)
    fig = go.Figure(go.Scatter(x=v, y=y, mode="lines", line=dict(color=INK, width=3, shape="hv")))
    for m in marks:
        share = float((v <= m).mean())
        fig.add_trace(go.Scatter(x=[m], y=[share], mode="markers+text", text=[f"{share:.0%}"], textposition="top left",
                                 cliponaxis=False, marker=dict(size=10, color=INK), showlegend=False))
        fig.add_vline(x=m, line_dash="dot", line_color=GREY)
    fig.add_hline(y=.5, line_dash="dot", line_color=GREY, annotation_text="median", annotation_position="bottom right")
    fig.update_layout(xaxis=dict(title=xtitle), yaxis=dict(title="% sudah kembali", tickformat=".0%", range=[0, 1.12]), showlegend=False)
    _show(fig, 300)


def dumbbell(labels, a, b, name_a, name_b, xrange=(1, 5)):
    """Rerata dua periode per variabel, dihubungkan garis (arah dan besar perubahan terlihat)."""
    labels = list(labels)
    fig = go.Figure()
    for l, x0, x1 in zip(labels, a, b):
        fig.add_trace(go.Scatter(x=[x0, x1], y=[l, l], mode="lines", line=dict(color=SOFT, width=4), showlegend=False, hoverinfo="skip"))
    fig.add_trace(go.Scatter(x=list(a), y=labels, mode="markers", name=name_a, marker=dict(size=12, color="#FFFFFF", line=dict(color=INK, width=2.5))))
    fig.add_trace(go.Scatter(x=list(b), y=labels, mode="markers", name=name_b, marker=dict(size=12, color=INK)))
    fig.update_layout(xaxis=dict(title="Rerata (1-5)", range=list(xrange)), yaxis=dict(autorange="reversed"), legend=dict(orientation="h", y=1.02, yanchor="bottom", x=0, xanchor="left"))
    _show(fig, 110 + 36 * len(labels))


def corr_bars(labels, rho, p_adj, xtitle="Korelasi Spearman (rho) terhadap waktu"):
    """Arah dan kekuatan tren per variabel. Hitam = nyata setelah koreksi Holm, abu = belum."""
    labels, rho, p_adj = list(labels), np.asarray(rho, float), np.asarray(p_adj, float)
    fig = go.Figure(go.Bar(x=rho, y=labels, orientation="h", marker_color=[(INK if p < 0.05 else SOFT) for p in p_adj],
                           text=[f"{r:+.2f}" for r in rho], textposition="outside", cliponaxis=False))
    fig.add_vline(x=0, line_color="#6B7280")
    lim = max(0.3, float(np.nanmax(np.abs(rho))) * 1.35)
    fig.update_layout(xaxis=dict(title=xtitle, range=[-lim, lim]), yaxis=dict(autorange="reversed"))
    _show(fig, 90 + 34 * len(labels))


def wait_curve(loket, wait, target, current):
    """Rerata tunggu menurut jumlah loket (garis), dengan target dan jumlah loket sekarang. Titik kosong = tidak stabil."""
    loket, wait = list(loket), np.asarray(wait, float)
    stable = ~np.isnan(wait)
    fig = go.Figure(go.Scatter(x=np.asarray(loket)[stable], y=wait[stable], mode="lines+markers+text", text=[f"{v:.1f}" for v in wait[stable]],
                               textposition="top right", cliponaxis=False, line=dict(color=INK, width=3), marker=dict(size=9, color=INK)))
    fig.add_hline(y=target, line_dash="dash", line_color="#6B7280", annotation_text=f"target {target:.0f} menit", annotation_position="top right")
    if current in loket and stable[loket.index(current)]:
        fig.add_vline(x=current, line_dash="dot", line_color=GREY, annotation_text="sekarang", annotation_position="top")
    fig.update_layout(xaxis=dict(title="Jumlah loket", dtick=1), yaxis=dict(title="Rerata tunggu (menit)", rangemode="tozero"), showlegend=False)
    _show(fig, 320)
