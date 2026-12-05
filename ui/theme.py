"""Gaya visual: sidebar hitam membulat, kartu abu-abu lembut, tombol pil hitam.
Warna dasar diatur di .streamlit/config.toml; sisanya di CSS di bawah."""
import streamlit as st

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Poppins:wght@400;500;600;700;800&display=swap');
:root { --ink:#0B0B0C; --card:#F5F5F7; --line:#E6E6EA; --muted:#8A8A93; --panel:#FFFFFF; --canvas:#EEEFF2; }
html, body, .stApp, .stApp p, .stApp li, .stApp label, .stApp h1, .stApp h2, .stApp h3, .stApp h4, .stApp h5, .stApp h6, .stApp button,
.stApp input, .stApp textarea, .stApp td, .stApp th, .stApp div[data-baseweb], .stApp [data-testid="stMarkdownContainer"], .stApp [data-testid="stMetric"] *
{ font-family: 'Poppins', 'Segoe UI', system-ui, sans-serif; }
[data-testid="stIconMaterial"], [data-testid="stIconMaterial"] *, .material-symbols-rounded { font-family: 'Material Symbols Rounded' !important; }
[data-testid="stApp"] { background: var(--canvas); }
header[data-testid="stHeader"] { background: transparent; pointer-events: none; }
header[data-testid="stHeader"] :is(button, a, [role="button"]) { pointer-events: auto; }
[data-testid="stDecoration"] { display: none; }

/* ---------- panel utama ---------- */
/* tiga lajur tetap: sidebar kiri | konten | rel/panel data kanan. Konten hanya memakai sisa ruang di antaranya. */
:root { --rail: 56px; --panel-w: 340px; --edge: 1rem; }
.stApp [data-testid="stVerticalBlock"] { gap: 1rem; }
.stApp [data-testid="stHorizontalBlock"] { gap: 1rem; }
[data-testid="stElementContainer"]:has(> [data-testid="stMarkdown"]) { width: 100% !important; }
/* Streamlit memberi margin -1rem pada markdown (untuk paragraf); kartu HTML tidak butuh itu, jadi jarak antarkartu ikut hilang */
[data-testid="stMarkdownContainer"]:has(> :is(.card, .stat, .promo, .topbar, .fp, .person, .step, .svc, .hero, .copy, .brand, .side-label)) { margin-bottom: 0; }
[data-testid="stMain"] { padding-right: calc(var(--rail) + var(--edge) * 2); transition: padding-right .2s ease, padding-left .2s ease; }
body:has(.st-key-datapanel_open) [data-testid="stMain"] { padding-right: calc(var(--panel-w) + var(--edge) * 2); }
/* sidebar dilipat: sisakan tempat untuk tombol buka sidebar supaya tidak menimpa konten */
body:has([data-testid="stSidebar"][data-collapsed="true"]) [data-testid="stMain"] { padding-left: 3.5rem; }
[data-testid="stMainBlockContainer"] {
  width: 100%; max-width: 1240px; min-width: 0; margin: var(--edge) auto 2rem; container-type: inline-size;
  background: var(--panel); border-radius: 30px; padding: 1.6rem 2rem 2.2rem !important; box-shadow: 0 18px 50px rgba(20,20,30,.08);
}
/* kolom boleh turun ke baris baru sesuai lebar konten (bukan lebar layar) */
[data-testid="stMainBlockContainer"] [data-testid="stHorizontalBlock"] { flex-wrap: wrap; }
[data-testid="stMainBlockContainer"] [data-testid="stColumn"] { min-width: min(100%, 230px); }
[data-testid="stMainBlockContainer"] [data-testid="stColumn"] > div, [data-testid="stMainBlockContainer"] [data-testid="stElementContainer"] { min-width: 0; max-width: 100%; }
[data-testid="stMainBlockContainer"] :is([data-testid="stDataFrame"], [data-testid="stPlotlyChart"], [data-testid="stTable"], img) { max-width: 100%; }
[data-testid="stMainBlockContainer"] [data-testid="stTable"], [data-testid="stMainBlockContainer"] [data-testid="stMarkdown"] table { display: block; overflow-x: auto; }
[data-testid="stMainBlockContainer"] [data-testid="stMarkdown"] { overflow-wrap: anywhere; }
[data-testid="stMainBlockContainer"] [data-testid="stMarkdownEllipsis"] { white-space: normal; overflow: visible; text-overflow: clip; }
h1, h2, h3, h4, h5 { letter-spacing: -.01em; font-weight: 700 !important; }
h5 { font-size: 1.15rem !important; margin-top: .6rem; }
[data-testid="stCaptionContainer"], .small { color: var(--muted); }
.small { font-size: .9rem; }
.hero b, .hero-card b { color: var(--ink); }

/* ---------- sidebar hitam membulat ---------- */
section[data-testid="stSidebar"] { background: transparent; border: 0 !important; box-shadow: none !important; }
[data-testid="stSidebarResizeHandle"], [data-testid="stSidebar"] [class*="resize"] { display: none; }
[data-testid="stSidebarContent"] {
  background: var(--ink); color: #fff; border-radius: 28px; margin: var(--edge) var(--edge) var(--edge) var(--edge); width: auto; box-sizing: border-box;
  height: calc(100vh - var(--edge) * 2); padding: 0 .6rem; overflow-x: hidden; overflow-y: auto;
}
[data-testid="stSidebar"] [data-testid="stElementContainer"], [data-testid="stSidebar"] [data-testid="stRadio"] { width: 100% !important; min-width: 0; }
[data-testid="stSidebar"] [data-testid="stVerticalBlock"] { gap: .35rem; }
[data-testid="stSidebarHeader"] { background: transparent; }
[data-testid="stSidebarHeader"] button, [data-testid="stSidebarCollapseButton"] button { color: #fff; }
[data-testid="stSidebarUserContent"] { padding: 0 .5rem 1.2rem; }
[data-testid="stSidebarContent"] * { color: #fff; }
.brand { display: flex; align-items: center; gap: .7rem; margin: .2rem 0 1.2rem .4rem; }
.brand svg { height: 44px; width: auto; flex: none; }
.brand b { font-size: 1.05rem; font-weight: 700; line-height: 1.15; letter-spacing: -.01em; }
.brand small { display: block; color: #8F8F98 !important; font-size: .7rem; font-weight: 400; letter-spacing: 0; }
.side-label { color: #8F8F98 !important; font-size: .72rem; letter-spacing: .12em; text-transform: uppercase; margin: .9rem 0 .15rem .4rem; }

/* radio -> menu sidebar (tanpa bulatan) */
[data-testid="stSidebar"] [data-testid="stRadioOption"] > div > div:first-child { display: none; }
[data-testid="stSidebar"] [data-testid="stRadioGroup"] { gap: .25rem; width: 100%; }
[data-testid="stSidebar"] [data-testid="stRadioGroup"] > div { width: 100%; }
[data-testid="stSidebar"] [data-testid="stRadioOption"] {
  display: flex; width: 100%; box-sizing: border-box; margin: 0; padding: .62rem .9rem; border-radius: 14px; cursor: pointer; transition: background .15s;
}
[data-testid="stSidebar"] [data-testid="stRadioOption"] p, [data-testid="stSidebar"] [data-testid="stRadioOption"] span { font-size: .92rem; font-weight: 500; color: #C9C9D0 !important; }
[data-testid="stSidebar"] [data-testid="stRadioOption"]:hover { background: #1B1B1F; }
[data-testid="stSidebar"] [data-testid="stRadioOption"][data-selected="true"] { background: #fff; }
[data-testid="stSidebar"] [data-testid="stRadioOption"][data-selected="true"] p,
[data-testid="stSidebar"] [data-testid="stRadioOption"][data-selected="true"] span { color: var(--ink) !important; font-weight: 700; }
/* pemisah menu utama dengan Informasi & Pengembang (dua opsi terakhir) */
.st-key-navmenu [data-testid="stRadioGroup"] > div:nth-last-child(2) { border-top: 1px solid #2E2E34; position: relative; }
.st-key-navmenu [data-testid="stRadioGroup"] > div:nth-last-child(2)::before {
  content: "LAINNYA"; position: absolute; top: .45rem; left: .9rem; font-size: .66rem; letter-spacing: .12em; color: #8F8F98; }
.st-key-navmenu [data-testid="stRadioGroup"] > div:nth-last-child(2) { margin-top: 1.4rem; padding-top: 1.9rem; }
/* saklar mode: dua pil */
.st-key-modeswitch [data-testid="stRadio"], .st-key-modeswitch [data-testid="stRadioGroup"] { width: 100%; }
.st-key-modeswitch [data-testid="stRadioGroup"] { flex-direction: row !important; background: #1B1B1F; padding: .25rem; border-radius: 999px; gap: 0 !important; }
.st-key-modeswitch [data-testid="stRadioGroup"] > div { flex: 1; }
.st-key-modeswitch [data-testid="stRadioOption"] { justify-content: center; border-radius: 999px !important; padding: .45rem .3rem !important; }
.st-key-modeswitch [data-testid="stRadioGroup"] > div { min-width: 0; }
.st-key-modeswitch [data-testid="stRadioOption"] p { font-size: .8rem !important; white-space: nowrap; }
.st-key-modeswitch [data-testid="stRadioOption"] > div { justify-content: center; }

/* ---------- topbar ---------- */
.topbar { display: flex; align-items: center; justify-content: space-between; margin-bottom: 1rem; }
.crumb { background: var(--card); border-radius: 999px; padding: .5rem 1.1rem; font-size: .85rem; color: var(--muted); }
.crumb b { color: var(--ink); font-weight: 600; }
.who { display: flex; align-items: center; gap: .6rem; }
.chip { background: var(--ink); color: #fff; border-radius: 999px; padding: .32rem .85rem; font-size: .75rem; font-weight: 600; }
.chip.light { background: var(--card); color: var(--ink); }

/* ---------- kartu ---------- */
[class*="st-key-card"], [class*="st-key-svc"], [class*="st-key-promo"], .st-key-nextstep {
  background: var(--card); border: 0 !important; border-radius: 22px; padding: 1.15rem 1.4rem !important;
}
[class*="st-key-card"] [class*="st-key-card"] { background: #fff; }
[data-testid="stForm"] { border: 0; padding: 0; background: transparent; }
.card { background: var(--card); border-radius: 22px; padding: 1.4rem 1.6rem; }
.card.dark { background: var(--ink); color: #fff; }
.card.dark * { color: #fff; }
.hero-card { display: flex; align-items: center; justify-content: space-between; gap: 1rem; overflow: hidden; min-height: 170px; }
.h-title { font-weight: 800; line-height: 1.2; letter-spacing: -.01em; margin: 0 0 .35rem; }
.hero-card .h-title { font-size: 2rem; }
.hero-card p { color: var(--muted); max-width: 30ch; margin: 0; line-height: 1.5; }
.hero-card svg { height: 150px; flex: none; }
.hero { font-size: 1.3rem; line-height: 1.5; }
.stat { display: flex; align-items: center; gap: .9rem; background: var(--card); border-radius: 22px; padding: 1.1rem 1.4rem; }
.stat b { font-size: 2.4rem; font-weight: 800; line-height: 1; }
.stat span { color: var(--muted); font-size: .85rem; line-height: 1.25; }
.promo { display: flex; align-items: center; justify-content: space-between; gap: 1rem; }
.promo .h-title { font-size: 1.1rem; }
.promo p { margin: 0; color: var(--muted); font-size: .85rem; line-height: 1.5; }
.promo svg { height: 96px; flex: none; }
.ring { --p: 0; width: 54px; height: 54px; border-radius: 50%; display: grid; place-items: center; flex: none;
        background: conic-gradient(var(--ink) calc(var(--p) * 1%), #DEDEE3 0); position: relative; }
.ring::before { content: ""; position: absolute; inset: 6px; background: var(--card); border-radius: 50%; }
.ring span { position: relative; font-size: .68rem; font-weight: 700; }
.ico { width: 46px; height: 46px; border-radius: 14px; background: #fff; display: grid; place-items: center; flex: none; }
.ico .material-symbols-rounded { font-size: 24px; }
.material-symbols-rounded { font-family: 'Material Symbols Rounded'; font-weight: normal; font-style: normal; line-height: 1;
                            letter-spacing: normal; text-transform: none; display: inline-block; white-space: nowrap; font-feature-settings: 'liga'; }
.svc { font-weight: 700; line-height: 1.2; }
.svc small { display: block; color: var(--muted); font-weight: 400; margin-top: .15rem; }
.tag { display: inline-block; border-radius: 999px; padding: .2rem .7rem; font-size: .75rem; font-weight: 600; background: #fff; }
.tag.good { background: #DCFCE7; color: #166534; } .tag.mid { background: #FEF3C7; color: #92400E; } .tag.bad { background: #FEE2E2; color: #991B1B; }
.score { font-weight: 700; } .score small { color: var(--muted); font-weight: 400; }
[class*="st-key-svc"] { padding: .55rem 1rem !important; }

/* ---------- kartu layanan & promo: satu baris rapat, tanpa kolom yang turun ke bawah ---------- */
[class*="st-key-svc"] [data-testid="stVerticalBlock"], .st-key-nextstep [data-testid="stVerticalBlock"], .st-key-promo_card [data-testid="stVerticalBlock"] { gap: 0; }
[class*="st-key-svc"] [data-testid="stHorizontalBlock"], .st-key-nextstep [data-testid="stHorizontalBlock"], .st-key-promo_card [data-testid="stHorizontalBlock"] {
  flex-wrap: nowrap !important; gap: .8rem; align-items: center;
}
[class*="st-key-svc"] [data-testid="stColumn"], .st-key-nextstep [data-testid="stColumn"], .st-key-promo_card [data-testid="stColumn"] { min-width: 0 !important; }
[class*="st-key-svc"] [data-testid="stElementContainer"], .st-key-nextstep [data-testid="stElementContainer"] { width: 100%; }
/* kolom ikon dan tombol berukuran tetap supaya semua baris sejajar */
[class*="st-key-svc"] [data-testid="stColumn"]:first-child { flex: 0 0 46px !important; width: 46px !important; }
[class*="st-key-svc"] [data-testid="stColumn"]:last-child { flex: 0 0 8.5rem !important; width: 8.5rem !important; }
.st-key-nextstep [data-testid="stColumn"]:first-child { flex: 0 0 54px !important; width: 54px !important; }
.st-key-nextstep [data-testid="stColumn"]:last-child { flex: 0 0 7rem !important; width: 7rem !important; }
[class*="st-key-svc"] .svc small, .st-key-nextstep .svc small { line-height: 1.3; }
.st-key-nextstep { padding: .9rem 1.2rem !important; }
.st-key-nextstep .svc small { font-size: .85rem; }
/* kartu promo: teks + tombol di kiri, gambar di kanan */
.st-key-promo_card [data-testid="stVerticalBlock"] { gap: .7rem; }
.st-key-promo_card [data-testid="stColumn"]:first-child [data-testid="stVerticalBlock"] { align-items: flex-start; }
.st-key-promo_card [data-testid="stColumn"]:first-child { flex: 1 1 0 !important; width: auto !important; }
.st-key-promo_card [data-testid="stColumn"]:last-child { flex: 0 0 auto !important; width: auto !important; }
.st-key-promo_card .promo svg { height: 104px; }
/* ruang sempit: kartu layanan boleh turun baris, tetapi rapi */
@container (max-width: 560px) {
  [class*="st-key-svc"] [data-testid="stHorizontalBlock"], .st-key-nextstep [data-testid="stHorizontalBlock"] { flex-wrap: wrap !important; row-gap: .5rem; }
  [class*="st-key-svc"] [data-testid="stColumn"]:not(:first-child):not(:last-child) { min-width: min(100%, 120px) !important; }
}

/* ---------- tombol: pil hitam ---------- */
[data-testid="stBaseButton-primary"], [data-testid="stBaseButton-primaryFormSubmit"] {
  background: var(--ink); color: #fff; border: 0; border-radius: 999px; font-weight: 600; padding: .45rem 1.3rem;
}
[data-testid="stBaseButton-primary"]:hover, [data-testid="stBaseButton-primaryFormSubmit"]:hover { background: #2A2A2E; color: #fff; }
[data-testid="stBaseButton-secondary"], [data-testid="stBaseButton-secondaryFormSubmit"], [data-testid="stPopover"] > div > button {
  background: #fff; color: var(--ink); border: 1px solid var(--line); border-radius: 999px; font-weight: 500;
}
[data-testid="stBaseButton-secondary"]:hover { border-color: var(--ink); color: var(--ink); }
[data-testid="stSidebar"] [data-testid="stBaseButton-secondary"] { background: #1B1B1F; border-color: #2A2A2E; }
[data-testid="stBaseButton-primary"] p, [data-testid="stBaseButton-primary"] span { color: #fff !important; }
[data-testid="stSidebar"] [data-testid="stBaseButton-secondary"] p { color: #fff !important; }

[data-testid="stBaseButton-primary"]:disabled { background: #D5D6DB; color: #8A8A93; }
[data-testid="stBaseButton-primary"]:disabled p, [data-testid="stBaseButton-primary"]:disabled span { color: #8A8A93 !important; }

/* ---------- input ---------- */
[data-baseweb="select"] > div, [data-baseweb="input"], [data-baseweb="textarea"], [data-testid="stNumberInputContainer"] {
  background: #fff !important; border-radius: 12px !important; border-color: var(--line) !important;
}
[data-testid="stFileUploaderDropzone"] { background: #fff; border-radius: 16px; border: 1px dashed #CFCFD6; }
[data-testid="stExpander"] { border: 0; background: var(--card); border-radius: 18px; }
[data-testid="stExpander"] details { border: 0; }
[data-testid="stExpander"] summary { font-weight: 600; }
div[data-testid="stMetric"] { background: #fff; border-radius: 16px; padding: .8rem 1rem; }
div[data-testid="stMetricValue"] { font-size: 1.7rem; font-weight: 800; }
div[data-testid="stMetricLabel"] p { color: var(--muted); }
[data-testid="stAlert"] { border-radius: 16px; border: 0; }
[data-testid="stDataFrame"] { border-radius: 14px; overflow: hidden; }
[data-testid="stSegmentedControl"] [data-testid^="stBaseButton-segmented_control"] { border-radius: 999px; border: 0; background: transparent; color: var(--muted); font-weight: 500; }
[data-testid="stSegmentedControl"] [data-testid="stBaseButton-segmented_controlActive"] { background: var(--ink); color: #fff; }
[data-testid="stSegmentedControl"] [data-testid="stBaseButton-segmented_controlActive"] * { color: #fff !important; }
[data-testid="stSegmentedControl"] > div { gap: .25rem; }
[class*="st-key-svc"] [data-testid^="stBaseButton"] { white-space: nowrap; padding: .4rem .9rem; }
hr { border-color: var(--line); }

/* ---------- kolom kanan tetap: rel ikon (tertutup) atau panel Kelola data (terbuka) ---------- */
.st-key-datapanel_closed, .st-key-datapanel_open {
  position: fixed; top: var(--edge); right: var(--edge); bottom: var(--edge); z-index: 1000000; box-sizing: border-box;
  background: #fff; border: 1px solid var(--line); box-shadow: 0 18px 50px rgba(20,20,30,.08);
}
.st-key-datapanel_closed { width: var(--rail); border-radius: 28px; padding: .55rem !important; align-items: center; }
.st-key-datapanel_closed [data-testid="stElementContainer"] { width: auto !important; }
.st-key-datapanel_closed [data-testid^="stBaseButton"] { width: 38px; height: 38px; min-height: 0; padding: 0; border: 0; border-radius: 50%; background: var(--ink); }
.st-key-datapanel_closed [data-testid^="stBaseButton"]:hover { background: #2A2A2E; }
.st-key-datapanel_closed [data-testid^="stBaseButton"] * { color: #fff !important; }
.st-key-datapanel_open { width: var(--panel-w); border-radius: 28px; padding: 1.1rem 1.2rem 1.4rem !important; overflow-x: hidden; overflow-y: auto; }
.st-key-datapanel_open [data-testid="stElementContainer"], .st-key-datapanel_open [data-testid="stColumn"] { min-width: 0; }
.st-key-datapanel_open [data-testid="stHorizontalBlock"] { flex-wrap: nowrap; gap: .5rem; }
.st-key-datapanel_open [data-testid="stVerticalBlock"] { gap: .8rem; }
.st-key-dp_close [data-testid^="stBaseButton"] { width: 36px; height: 36px; min-height: 0; padding: 0; border-radius: 50%; }
.st-key-dp_close { display: flex; justify-content: flex-end; }
.st-key-datapanel_open [data-testid="stTabs"] [role="tablist"] { gap: .9rem; }
.dp-title { font-weight: 800; font-size: 1.25rem; }
/* layar sempit: panel menumpuk di atas konten, bukan mendorongnya */
@media (max-width: 1180px) { body:has(.st-key-datapanel_open) [data-testid="stMain"] { padding-right: calc(var(--rail) + var(--edge) * 2); }
  .st-key-datapanel_open { width: min(var(--panel-w), calc(100vw - var(--edge) * 2)); box-shadow: 0 18px 60px rgba(20,20,30,.28); } }
@media (max-width: 760px) { :root { --rail: 46px; --edge: .6rem; } }

/* ---------- rencana form ---------- */
.fp-eq { display: flex; align-items: stretch; gap: .6rem; flex-wrap: wrap; }
.fp-op { align-self: center; font-size: 1.6rem; font-weight: 300; color: var(--muted); }
.fp-tile { flex: 1 1 140px; background: #fff; border-radius: 18px; padding: .9rem 1.1rem; }
.fp-tile .l { font-size: .85rem; color: var(--muted); }
.fp-tile .v { font-size: 2.1rem; font-weight: 800; line-height: 1.15; }
.fp-tile .v small { font-size: .9rem; font-weight: 500; color: var(--muted); }
.fp-tile .n { font-size: .78rem; color: var(--muted); margin-top: .2rem; line-height: 1.35; }
.fp-tile.total { background: var(--ink); }
.fp-tile.total .l, .fp-tile.total .v small, .fp-tile.total .n { color: #B5B5BD; } .fp-tile.total .v { color: #fff; }
.fp-check { background: #fff; border-radius: 18px; padding: 1rem 1.2rem 1.1rem; margin-top: .8rem; }
.fp-head { display: flex; justify-content: space-between; align-items: center; gap: .6rem; flex-wrap: wrap; font-weight: 700; }
.fp-meter { position: relative; height: 14px; background: #E6E6EA; border-radius: 999px; margin: 2.1rem 0 .5rem; }
.fp-fill { height: 100%; border-radius: 999px; background: var(--ink); }
.fp-fill.bad { background: #DC2626; }
.fp-tick { position: absolute; top: -8px; bottom: -8px; width: 0; border-left: 2px dashed #6B7280; }
.fp-tick span { position: absolute; bottom: 100%; left: 0; transform: translateX(-50%); white-space: nowrap; font-size: .75rem; font-weight: 600; margin-bottom: 2px; }
.fp-scale { display: flex; justify-content: space-between; font-size: .75rem; color: var(--muted); }
.fp-how { display: grid; grid-template-columns: repeat(auto-fit, minmax(210px, 1fr)); gap: .9rem; margin-top: 1rem; padding-top: .9rem; border-top: 1px solid var(--line); }
.fp-how b { display: block; font-size: .85rem; margin-bottom: .15rem; }
.fp-how span { font-size: .8rem; color: var(--muted); line-height: 1.45; display: block; }

/* ---------- halaman Informasi & Pengembang ---------- */
[data-testid="stTabs"] [role="tablist"] { gap: 1.6rem; padding: 0; border-bottom: 1px solid var(--line); flex-wrap: wrap; row-gap: 0; }
[data-testid="stTabs"] [role="tab"] { font-weight: 600; padding: .7rem 0 .75rem; margin: 0; height: auto; }
[data-testid="stTabs"] [role="tab"] p { font-weight: 600; margin: 0; white-space: nowrap; }
[data-testid="stTabs"] [data-baseweb="tab-highlight"] { height: 3px; border-radius: 3px; background: var(--ink); }
[data-testid="stTabs"] [data-baseweb="tab-border"] { display: none; }
[data-testid="stTabs"] [role="tabpanel"] { padding-top: 1.2rem; }
[data-testid="stTabs"] [role="tabpanel"] > [data-testid="stVerticalBlock"] { gap: 1rem; }
.step { display: flex; gap: .9rem; align-items: flex-start; margin: .2rem 0 .9rem; }
.step .n { width: 30px; height: 30px; border-radius: 50%; background: var(--ink); color: #fff; display: grid; place-items: center; font-weight: 700; font-size: .85rem; flex: none; }
.step div { line-height: 1.5; }
.person { text-align: center; margin-bottom: 1.2rem; }
.person img { width: 112px; height: 112px; border-radius: 50%; object-fit: cover; background: #fff; margin: 0 auto .7rem; display: block; border: 4px solid #fff; box-shadow: 0 6px 18px rgba(20,20,30,.10); }
.person .nm { font-weight: 700; line-height: 1.25; }
.person .sub { color: var(--muted); font-size: .82rem; margin-top: .15rem; }
.person.lead { background: var(--ink); border-radius: 22px; padding: 1.6rem 1.2rem; }
.person.lead * { color: #fff !important; }
.person.lead .role { background: #26262B; }
.person.lead { margin-bottom: 0; }
.person.lead .sub { color: #B5B5BD !important; }
.person.lead img { width: 128px; height: 128px; border-color: #26262B; }
.role { display: inline-block; border-radius: 999px; padding: .2rem .8rem; font-size: .72rem; font-weight: 600; background: #fff; color: var(--ink); margin-bottom: .8rem; }
.copy { text-align: center; color: var(--muted); font-size: .85rem; margin-top: .6rem; }
.topbar { flex-wrap: wrap; gap: .5rem; }
.crumb { min-width: 0; overflow-wrap: anywhere; }
.promo > div, .hero-card > div { min-width: 0; }
@container (max-width: 640px) {
  .hero-card svg, .promo svg, .topbar .chip { display: none; }
  .hero-card .h-title { font-size: 1.6rem; } .hero-card p { max-width: none; }
  .hero-card { min-height: 0; }
}
@media (max-width: 760px) {
  [data-testid="stMainBlockContainer"] { padding: 1rem !important; border-radius: 22px; }
}
</style>
"""

LOGO = """<svg viewBox="0 0 48 60" aria-hidden="true"><path d="M24 2C24 2 4 26 4 39a20 20 0 0 0 40 0C44 26 24 2 24 2Z" fill="#fff"/>
<path d="M13 39c0-6 3-12 7-17" fill="none" stroke="#0B0B0C" stroke-width="2.6" stroke-linecap="round" opacity=".25"/>
<path d="M24 30v16M16 38h16" stroke="#0B0B0C" stroke-width="4.2" stroke-linecap="round"/></svg>"""

HERO_ART = """<svg viewBox="0 0 190 160" fill="none" stroke="#0B0B0C" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
<path d="M80 10C80 10 30 70 30 104a50 50 0 0 0 100 0C130 70 80 10 80 10Z" fill="#fff"/>
<path d="M52 98c0-14 6-26 14-38" stroke-width="2.4" opacity=".35"/>
<circle cx="62" cy="102" r="11" fill="#fff"/><circle cx="98" cy="102" r="11" fill="#fff"/><path d="M73 101h14"/><path d="M51 99l-8-3M109 99l8-3"/>
<circle cx="62" cy="102" r="2.4" fill="#0B0B0C" stroke="none"/><circle cx="98" cy="102" r="2.4" fill="#0B0B0C" stroke="none"/>
<path d="M68 124c7 7 17 7 24 0"/>
<path d="M130 108c14-4 24-14 28-32" /><path d="M158 76c-2-6 3-10 7-7 3 3 0 8-3 12"/><path d="M150 62l-4-10M161 60l1-11M170 66l8-7" stroke-width="2.4"/>
<path d="M150 20c-6-9-18-4-14 6 3 8 14 12 14 12s11-4 14-12c4-10-8-15-14-6Z" fill="#0B0B0C" stroke="none" transform="translate(-6 -6) scale(.55) translate(120 20)"/>
</svg>"""

BOOK_ART = """<svg viewBox="0 0 150 120" fill="none" stroke="#0B0B0C" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
<path d="M12 70c20-6 40-4 63 8 23-12 43-14 63-8v36c-20-6-40-4-63 8-23-12-43-14-63-8Z" fill="#fff"/><path d="M75 78v36"/>
<path d="M75 8v-0M44 22l-6-5M106 22l6-5M32 44h-7M118 44h7" stroke-width="2.4"/>
<path d="M60 40a15 15 0 1 1 30 0c0 6-3 9-5 12-1 2-1 4-1 6H66c0-2 0-4-1-6-2-3-5-6-5-12Z" fill="#fff"/><path d="M66 64h18M69 70h12"/></svg>"""


def apply():
    st.session_state["_card_n"] = 0  # penomoran kartu dimulai ulang tiap render agar kuncinya stabil
    st.markdown(CSS, unsafe_allow_html=True)


def topbar(mode: str, page: str):
    st.markdown(f"<div class='topbar'><div class='crumb'>{mode} &nbsp;/&nbsp; <b>{page}</b></div>"
                f"<div class='who'><span class='chip{'' if mode == 'Menu Ahli' else ' light'}'>{mode}</span></div></div>",
                unsafe_allow_html=True)


def hero(title: str, text: str, art: str = HERO_ART):
    st.markdown(f"<div class='card hero-card'><div><div class='h-title'>{title}</div><p>{text}</p></div>{art}</div>", unsafe_allow_html=True)


def stat(value, label: str):
    st.markdown(f"<div class='stat'><b>{value}</b><span>{label}</span></div>", unsafe_allow_html=True)


def icon(name: str) -> str:
    return f"<span class='ico'><span class='material-symbols-rounded'>{name}</span></span>"


def ring(pct: float) -> str:
    return f"<span class='ring' style='--p:{pct:.0f}'><span>{pct:.0f}%</span></span>"


def header(title: str, caption: str = ""):
    """Judul halaman dalam kartu, dipakai semua halaman selain Beranda."""
    st.markdown(f"<div class='card' style='margin-bottom:1rem'><div class='h-title' style='font-size:1.4rem'>{title}</div>"
                f"<span class='small'>{caption}</span></div>", unsafe_allow_html=True)


def form_plan(rows: list, pooled: dict, k_items: int, expert: bool) -> str:
    """Rencana form: jumlah per sesi dijumlahkan jadi total, lalu dibandingkan dengan batas minimum analisis."""
    total, need = pooled["total"], pooled["need"]
    tiles = "<span class='fp-op'>+</span>".join(
        f"<div class='fp-tile'><div class='l'>Sesi {r['Sesi']}</div><div class='v'>{r['Form yang dibagikan']} <small>form</small></div>"
        f"<div class='n'>1 dari setiap {r['Beri form ke setiap donor ke-']} donor</div></div>" for r in rows)
    eq = (f"{tiles}<span class='fp-op'>=</span><div class='fp-tile total'><div class='l'>Total dibagikan</div>"
          f"<div class='v'>{total} <small>form</small></div><div class='n'>semua sesi digabung</div></div>")
    top = max(total, need) * 1.15 or 1
    cls = "" if pooled["ok"] else " bad"
    tag = ("<span class='tag good'>Sudah cukup</span>" if pooled["ok"] else f"<span class='tag bad'>Kurang {pooled['gap']} form</span>")
    g = ("Batas dihitung dengan rumus Green (1991): jumlah terbesar dari 50 + 8k atau 104 + k, dengan k = " f"{k_items} pertanyaan. " if expert else "")
    how = ("<div class='fp-how'>"
           "<div><b>Angka per sesi</b><span>Dihitung dari perkiraan donor tiap sesi, supaya persentase di sesi itu cukup tepat (rumus Cochran).</span></div>"
           f"<div><b>Batas minimum: {need}</b><span>{g}Syarat agar bisa mencari layanan yang paling memengaruhi donor kembali. "
           "Datanya digabung dari semua sesi, jadi yang dibandingkan adalah <u>total</u>, bukan per sesi.</span></div>"
           "<div><b>Kenapa tidak semua donor?</b><span>Cukup sebagian donor, dipilih bergiliran. Hasilnya tetap mewakili semua donor dan petugas tidak kewalahan.</span></div></div>")
    return (f"<div class='fp'><div class='fp-eq'>{eq}</div><div class='fp-check'>"
            f"<div class='fp-head'><span>Apakah jumlah form cukup?</span>{tag}</div>"
            f"<div class='fp-meter'><div class='fp-fill{cls}' style='width:{total / top * 100:.1f}%'></div>"
            f"<div class='fp-tick' style='left:{need / top * 100:.1f}%'><span>batas minimum {need}</span></div></div>"
            f"<div class='fp-scale'><span>0</span><span>Total dibagikan: {total} form</span></div>{how}</div></div>")
