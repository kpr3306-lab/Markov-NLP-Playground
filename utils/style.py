def load_css():
    return """
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Mono:wght@400;700&family=Syne:wght@400;600;700;800&display=swap');

:root{
  --bg:#0A0E1A;--bg2:#111827;--bg3:#1a2235;--bg4:#0d1321;
  --teal:#00F5D4;--purple:#7B61FF;--pink:#FF6B9D;--amber:#FBBF24;--red:#FF6B6B;
  --text:#E2E8F0;--muted:#6B7280;
  --border:rgba(0,245,212,0.15);
  --glow:0 0 24px rgba(0,245,212,0.22);
  --focus: rgba(0,245,212,0.18);
}

/* Base */
html,body,[class*="css"]{
  font-family:'Space Mono', ui-monospace, SFMono-Regular, Menlo, Monaco, monospace!important;
  background-color:var(--bg)!important;
  color:var(--text)!important;
  -webkit-font-smoothing:antialiased;
  -moz-osx-font-smoothing:grayscale;
}

/* Keep layout */
.block-container{
  padding-top:1.5rem!important;
  padding-bottom:3rem!important;
  max-width:1100px!important;
}

/* Do not hide header that controls sidebar toggle */
#MainMenu, footer { visibility:hidden; }
header { background: transparent !important; }

/* Sidebar base: remove extra top padding so header can sit at the very top */
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0b1a2a 0%, #0f172a 100%) !important;
    padding-top: 0 !important;
    border-right: 1px solid rgba(45,212,191,0.06) !important;
}

/* Sidebar header pinned to top as a heading */
.sidebar-header {
    position: -webkit-sticky;
    position: sticky;
    top: 0;
    z-index: 9999;
    display: block;
    text-align: center;
    padding: 14px 12px;
    margin: 0 6px 8px 6px;
    border-radius: 10px;
    background: linear-gradient(180deg, rgba(255,255,255,0.02), transparent);
    backdrop-filter: blur(4px);
    -webkit-backdrop-filter: blur(4px);
    border: 1px solid rgba(148,163,184,0.04);
}

/* Make the header visually prominent as a heading */
.sidebar-icon { font-size: 1.8rem; opacity: 0.95; display:block; margin:0 auto; }
.sidebar-title {
    color: #7dd3fc;
    font-size: 1.08rem;
    font-weight: 800;
    margin-top: 6px;
    letter-spacing: -0.01em;
}
.sidebar-subtitle { color: #94a3b8; font-size: 0.75rem; margin-top: 2px; }

/* Navigation links */
section[data-testid="stSidebar"] a {
    border-radius: 10px;
    color: #cbd5f5;
    text-decoration: none;
    transition: all 0.18s ease;
    font-size: .88rem;
}
section[data-testid="stSidebar"] a:hover {
    background: rgba(56, 189, 248, 0.08);
    color: #67e8f9;
}
section[data-testid="stSidebar"] a[aria-current="page"] {
    background: rgba(20, 184, 166, 0.15);
    border: 1px solid rgba(45, 212, 191, 0.4);
    color: #5eead4;
    font-weight: 600;
}

/* Sidebar controls and collapsed reopen button */
[data-testid="collapsedControl"] {
    display: flex !important;
    visibility: visible !important;
    opacity: 1 !important;
    z-index: 99999 !important;
    align-items: center !important;
    justify-content: center !important;
}

/* Divider */
.sidebar-divider {
    border-color: rgba(148, 163, 184, 0.12);
    margin: 12px 0;
}

/* Typography */
.main-title{
  font-family:'Syne',sans-serif!important;
  font-size:2.6rem;font-weight:800;
  background:linear-gradient(135deg,#00F5D4 0%,#4facfe 45%,#8e2de2 100%);
  -webkit-background-clip:text;-webkit-text-fill-color:transparent;background-clip:text;
  line-height:1.15;margin:0 0 .4rem;
}
.page-title{
  font-family:'Syne',sans-serif!important;
  font-size:1.9rem;font-weight:800;
  background:linear-gradient(135deg,#00F5D4 0%,#7B61FF 100%);
  -webkit-background-clip:text;-webkit-text-fill-color:transparent;background-clip:text;
}
.page-subtitle{ color:#6B7280; font-size:.82rem; margin:0 0 1rem; }

/* Buttons */
.stButton>button{
  background:linear-gradient(135deg,#00F5D4 0%,#00c4a8 100%)!important;
  color:#0A0E1A!important;
  border-radius:8px!important;
  font-family:'Syne',sans-serif!important;
  font-weight:700!important;
  padding:.5rem 1.1rem!important;
  transition:transform .12s ease, box-shadow .12s ease;
}
.stButton>button:hover{ transform:translateY(-2px)!important; box-shadow:0 8px 20px rgba(0,245,212,.12)!important; }
.pill-btn .stButton>button{
  background:rgba(0,245,212,.06)!important;color:#00F5D4!important;
  border:1px solid rgba(0,245,212,.22)!important;border-radius:999px!important;
  padding:.25rem .85rem!important;font-size:.72rem!important;font-weight:600!important;
}

/* Inputs */
.stTextInput input,.stTextArea textarea{
  background:#1a2235!important;border:1px solid rgba(0,245,212,.12)!important;
  border-radius:8px!important;color:#E2E8F0!important;
  font-family:'Space Mono',monospace!important;font-size:.84rem!important;
}
.stTextInput input:focus,.stTextArea textarea:focus{
  border-color:rgba(0,245,212,.5)!important;box-shadow:0 0 0 3px rgba(0,245,212,.06)!important;
}

/* Tabs */
[data-testid="stTabs"] [data-baseweb="tab-list"]{background:transparent!important;border-bottom:1px solid rgba(0,245,212,.06)!important;}
[data-testid="stTabs"] [data-baseweb="tab"]{
  background:transparent!important;color:#9CA3AF!important;
  font-family:'Syne',sans-serif!important;font-weight:600!important;font-size:.86rem!important;
  padding:.55rem 1.1rem!important;border-bottom:2px solid transparent!important;transition:all .16s!important;
}
[data-testid="stTabs"] [aria-selected="true"]{color:#00F5D4!important;border-bottom:2px solid #00F5D4!important;}

/* Module card */
.module-card{
  background:linear-gradient(160deg,#111827,#0d1321);min-height:132px;border:1px solid rgba(0,245,212,.08);
  border-radius:12px;padding:1.1rem;height:100%;
  transition:transform .18s ease, box-shadow .18s ease, border-color .18s ease;
  position:relative;overflow:hidden;
}
.module-card:hover{
  border-color:rgba(0,245,212,.36);transform:translateY(-4px);
  box-shadow:0 10px 30px rgba(0,245,212,.08);
}
.module-card .card-icon{font-size:1.6rem;margin-bottom:.5rem;display:block;}
.module-card h3{
  font-family:'Syne',sans-serif!important;font-size:.95rem;font-weight:700;color:#00F5D4!important;margin:0 0 .35rem;
}
.module-card p{color:#9CA3AF;font-size:.78rem;margin:0;line-height:1.6;}

/* Metric cards */
[data-testid="stMetric"]{
  background:var(--bg2)!important;border:1px solid rgba(0,245,212,.08)!important;
  border-radius:12px!important;padding:.9rem 1rem!important;transition:all .2s!important;
}
[data-testid="stMetric"]:hover{border-color:rgba(0,245,212,.32)!important;box-shadow:var(--glow)!important;}
[data-testid="stMetricLabel"]{color:#9CA3AF!important;font-size:.66rem!important;letter-spacing:.08em!important;text-transform:uppercase!important;}
[data-testid="stMetricValue"]{color:#00F5D4!important;font-size:1.5rem!important;font-weight:700!important;}

/* DataFrame */
[data-testid="stDataFrame"]{border:1px solid rgba(0,245,212,.08)!important;border-radius:10px!important;overflow:auto!important;}
[data-testid="stDataFrame"] th{background:#1a2235!important;color:#00F5D4!important;font-size:.72rem!important;letter-spacing:.06em!important;}
[data-testid="stDataFrame"] td{color:#CBD5E1!important;font-size:.8rem!important;}

/* Code blocks */
code,pre{background:#0f1724!important;border:1px solid rgba(0,245,212,.08)!important;border-radius:6px!important;color:#a6e22e!important;padding:.5rem!important;}

/* Result box */
.result-box{
  background:linear-gradient(135deg,rgba(0,245,212,.03),rgba(123,97,255,.03));
  border:1px solid rgba(0,245,212,.16);border-left:3px solid #00F5D4;
  border-radius:12px;padding:1.1rem 1.4rem;font-family:'Space Mono',monospace;
  font-size:.87rem;line-height:1.7;color:#CBD5E1;margin-top:.75rem;
}

/* Chips */
.chip{display:inline-block;padding:3px 12px;border-radius:999px;font-size:.67rem;font-weight:700;letter-spacing:.08em;margin:3px;cursor:default;}
.chip-teal{background:rgba(0,245,212,.08);color:#00F5D4;border:1px solid rgba(0,245,212,.22);}
.chip-purple{background:rgba(123,97,255,.08);color:#A78BFA;border:1px solid rgba(123,97,255,.18);}

.chip-pink{background:rgba(255,107,157,.08);color:#FF6B9D;border:1px solid rgba(255,107,157,.2);}
.chip-amber{background:rgba(251,191,36,.08);color:#FBBF24;border:1px solid rgba(251,191,36,.2);}

/* Ambient background */
[data-testid="stAppViewContainer"]{
  background:
    radial-gradient(ellipse 60% 40% at 10% 0%,rgba(123,97,255,.10),transparent 70%),
    radial-gradient(ellipse 50% 40% at 95% 15%,rgba(0,245,212,.07),transparent 70%),
    var(--bg)!important;
}

/* Hero */
.hero-box{
  position:relative;overflow:hidden;
  background:linear-gradient(135deg,rgba(17,24,39,.9),rgba(13,19,33,.9));
  border:1px solid rgba(0,245,212,.14);border-radius:18px;
  padding:1.6rem 1.9rem;margin-bottom:1.4rem;
}
.hero-box::before{
  content:"";position:absolute;inset:-40%;z-index:0;pointer-events:none;
  background:conic-gradient(from 0deg,transparent 0 70%,rgba(0,245,212,.10) 80%,rgba(123,97,255,.12) 90%,transparent);
  animation:spin 14s linear infinite;
}
.hero-box>*{position:relative;z-index:1;}
@keyframes spin{to{transform:rotate(360deg);}}

/* Section label */
.section-label{
  display:inline-flex;align-items:center;gap:.5rem;margin:.4rem 0 .6rem;
  font-family:'Syne',sans-serif;font-size:.66rem;font-weight:700;letter-spacing:.18em;
  color:#64748B;text-transform:uppercase;
}
.section-label::before{
  content:"";width:7px;height:7px;border-radius:50%;background:#00F5D4;
  box-shadow:0 0 10px #00F5D4;animation:pulse 2.4s ease-in-out infinite;
}
@keyframes pulse{50%{opacity:.35;transform:scale(.7);}}

/* Generic glass card */
.card{
  background:linear-gradient(160deg,rgba(17,24,39,.92),rgba(13,19,33,.92));
  border:1px solid rgba(0,245,212,.1);border-radius:14px;padding:1rem 1.2rem;
}

/* Probability-coloured word chain (sentence scorer) */
.chain{display:flex;flex-wrap:wrap;align-items:center;gap:.35rem .2rem;line-height:1;}
.chain .tok{padding:.45rem .7rem;border-radius:8px;background:#1a2235;color:#E2E8F0;font-size:.9rem;
  border:1px solid rgba(255,255,255,.06);}
.chain .arc{display:flex;flex-direction:column;align-items:center;font-size:.62rem;font-weight:700;min-width:44px;}
.chain .arc i{display:block;height:3px;width:100%;border-radius:2px;margin-top:3px;}

/* Segmented control / pills tint */
[data-testid="stButtonGroup"] button[aria-checked="true"],
[data-testid="stButtonGroup"] button[kind$="Active"]{
  background:rgba(0,245,212,.14)!important;color:#00F5D4!important;border-color:rgba(0,245,212,.5)!important;
}

/* Sidebar nav section headers */
[data-testid="stNavSectionHeader"]{color:#475569!important;font-size:.62rem!important;letter-spacing:.16em;text-transform:uppercase;}

/* Word-by-word reveal for generated text */
.reveal span{opacity:0;display:inline-block;animation:wordin .35s ease forwards;}
@keyframes wordin{from{opacity:0;transform:translateY(6px);filter:blur(3px);}to{opacity:1;transform:none;filter:none;}}

/* Footer */
.footer{text-align:center;padding:2rem 0 1rem;color:#374151;font-size:.7rem;border-top:1px solid rgba(0,245,212,.04);margin-top:3rem;}
.footer span{color:#00F5D4;}

/* Scrollbar */
::-webkit-scrollbar{width:6px;height:6px;}
::-webkit-scrollbar-track{background:#0A0E1A;}
::-webkit-scrollbar-thumb{background:rgba(0,245,212,.35);border-radius:4px;}
::-webkit-scrollbar-thumb:hover{background:#00F5D4;}

/* Accessibility focus */
:focus {
  outline: 3px solid var(--focus);
  outline-offset: 2px;
  box-shadow: 0 0 0 4px rgba(0,245,212,0.06);
}

/* Reduced motion preference */
@media (prefers-reduced-motion: reduce) {
  * { transition: none !important; animation: none !important; }
}

/* Responsive tweaks */
@media (max-width: 640px) {
  .block-container { padding-left: 1rem !important; padding-right: 1rem !important; }
  .main-title { font-size: 1.6rem; }
  .page-title { font-size: 1.1rem; }
  .hero-box { padding: 1rem; }
}

/* Make clickable elements show pointer */
.module-card, .chip, section[data-testid="stSidebar"] a, .stButton>button { cursor: pointer; }

</style>
"""


# ── Shared page helpers ────────────────────────────────────────────────────────
import html as _html
import plotly.graph_objects as go
import plotly.io as pio
import streamlit as st

pio.templates["markov"] = go.layout.Template(layout=dict(
    paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
    font=dict(family="Space Mono, monospace", color="#E2E8F0", size=10),
    colorway=["#00F5D4", "#A78BFA", "#FF6B9D", "#FBBF24", "#60A5FA", "#34D399"],
    xaxis=dict(gridcolor="rgba(255,255,255,.05)", zeroline=False),
    yaxis=dict(gridcolor="rgba(255,255,255,.05)", zeroline=False),
    hoverlabel=dict(bgcolor="#111827", bordercolor="#00F5D4",
                    font=dict(family="Space Mono, monospace", color="#E2E8F0")),
    title=dict(font=dict(family="Syne, sans-serif", color="#00F5D4", size=13)),
    margin=dict(l=10, r=10, t=30, b=10),
))
pio.templates.default = "markov"
SEQ = [[0, "#1a2235"], [0.4, "#7B61FF"], [1, "#00F5D4"]]   # shared sequential colourscale


def chart(fig):
    # theme=None so Streamlit's own theme doesn't override the "markov" template
    st.plotly_chart(fig, width="stretch", theme=None)


def hero(icon, title, subtitle):
    st.markdown(f'<div class="hero-box"><p class="page-title">{icon} {title}</p>'
                f'<p class="page-subtitle">{subtitle}</p></div>', unsafe_allow_html=True)


def label(text):
    st.markdown(f'<span class="section-label">{_html.escape(text)}</span>', unsafe_allow_html=True)


def footer(title, tagline):
    st.markdown(f'<div class="footer">{title} &nbsp;·&nbsp; Markov NLP Playground<br>'
                f'<span>{tagline}</span></div>', unsafe_allow_html=True)
