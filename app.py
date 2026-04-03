import streamlit as st
from utils.style import load_css

st.set_page_config(page_title="Markov NLP Playground", page_icon="🧠", layout="wide", initial_sidebar_state="expanded")
st.markdown(load_css(), unsafe_allow_html=True)

with st.sidebar:
    st.markdown("""
    <div class="sidebar-header">
        <div class="sidebar-icon">🔗</div>
        <div class="sidebar-title">NLP Playground</div>
        <div class="sidebar-subtitle">Stochastic NLP Explorer</div>
    </div>
    <hr class="sidebar-divider">
    """, unsafe_allow_html=True)

# ── Shared session state init ──────────────────────────────────────────────────
if "training_text" not in st.session_state:
    with open("data/default_corpus.txt") as f:
        st.session_state.training_text = f.read()

# ── Hero ───────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="hero-box">
  <div style="font-size:.68rem;font-weight:700;letter-spacing:.2em;color:#00F5D4;
              text-transform:uppercase;margin-bottom:.6rem;">
    B.Tech · Data Science · Stochastic Processes &amp; Applications
  </div>
  <p class="main-title">🧠 Markov Chain Applications in NLP</p>
  <p style="color:#94A3B8;font-size:.88rem;max-width:660px;line-height:1.85;margin:0;">
    An interactive playground exploring <strong style="color:#00F5D4;">probabilistic
    language modeling</strong> with Markov Chains — from text generation to transition
    matrices and word-graph visualisation.
  </p>
  <div style="margin-top:1.1rem;">
    <span class="chip chip-teal">BIGRAM MODEL</span>
    <span class="chip chip-purple">TEXT GENERATION</span>
    <span class="chip chip-pink">POS TAGGING</span>
    <span class="chip chip-amber">TRANSITION MATRIX</span>
  </div>
</div>
""", unsafe_allow_html=True)

# ── Markov property banner ─────────────────────────────────────────────────────
st.markdown("""
<div style="background:#111827;border:1px solid rgba(123,97,255,.2);border-radius:12px;
            padding:.9rem 1.4rem;margin-bottom:1.75rem;display:flex;
            align-items:center;gap:1.2rem;flex-wrap:wrap;">
  <div style="font-size:1.5rem;">📐</div>
  <div>
    <div style="font-family:'Syne',sans-serif;font-size:.82rem;font-weight:700;
                color:#A78BFA;margin-bottom:.2rem;">The Markov Property</div>
    <div style="font-family:'Space Mono',monospace;font-size:.8rem;color:#CBD5E1;">
      P(X<sub>t+1</sub> | X<sub>t</sub>, X<sub>t−1</sub>, …) = P(X<sub>t+1</sub> | X<sub>t</sub>)
      &nbsp;→&nbsp;
      <span style="color:#00F5D4;font-weight:700;">next word depends only on current word</span>
    </div>
  </div>
</div>
""", unsafe_allow_html=True)

# ── Module cards — row 1 ───────────────────────────────────────────────────────
st.markdown('<span class="section-label">PROJECT MODULES — click a card to navigate</span>',
            unsafe_allow_html=True)

modules = [
    ("📂","Training Dataset",
     "Load & edit the corpus. All models draw from this shared text.",
     "pages/1_Training_Data.py"),
    ("✍️","Text Generator",
     "Walk the Markov chain to generate novel sentences word by word.",
     "pages/2_Text_Generator.py"),
    ("🔮","Next Word Prediction",
     "Explore P(w′|w): the probability distribution over all successor words.",
     "pages/3_Next_Word_Prediction.py"),
    ("📊","Sentence Probability",
     "Compute the joint probability of a sentence under the bigram model.",
     "pages/4_Sentence_Probability.py"),
]

cols = st.columns(4, gap="medium")
for col, (icon, title, desc, path) in zip(cols, modules):
    with col:
        st.markdown(f"""
        <div class="module-card">
          <span class="card-icon">{icon}</span>
          <h3>{title}</h3>
          <p>{desc}</p>
        </div>""", unsafe_allow_html=True)
        st.page_link(path, label="Open →", use_container_width=True)

st.markdown("<div style='height:.7rem'></div>", unsafe_allow_html=True)

# ── Module cards — row 2 ───────────────────────────────────────────────────────
modules2 = [
    ("📈","Transition Matrix",
     "Interactive n×n heatmap where P[i,j] = P(wⱼ | wᵢ).",
     "pages/5_Transition_Matrix.py"),
    ("🌐","Visualizations",
     "Interactive word-graph, state simulator, stationary distribution.",
     "pages/6_Visualizations.py"),
    ("🏷️","POS Tagger",
     "Tag every word with its grammatical role using NLTK.",
     "pages/8_POS_Tagger.py"),
    ("📘","About & References",
     "Theory, tech stack, algorithms, and academic references.",
     "pages/7_About_Project.py"),
]

cols2 = st.columns(4, gap="medium")
for col, (icon, title, desc, path) in zip(cols2, modules2):
    with col:
        st.markdown(f"""
        <div class="module-card">
          <span class="card-icon">{icon}</span>
          <h3>{title}</h3>
          <p>{desc}</p>
        </div>""", unsafe_allow_html=True)
        st.page_link(path, label="Open →", use_container_width=True)

# ── How it works ───────────────────────────────────────────────────────────────
st.markdown("<br>", unsafe_allow_html=True)
st.markdown('<span class="section-label">HOW THE MODEL WORKS</span>', unsafe_allow_html=True)

c1, c2, c3 = st.columns(3, gap="medium")
for col, (num, hdr, clr, body) in zip([c1,c2,c3],[
    ("1️⃣","Train on Corpus","#00F5D4",
     "Scan every consecutive pair (wᵢ, wᵢ₊₁) across the corpus and count how often each word-to-word transition occurs."),
    ("2️⃣","Build Transition Table","#A78BFA",
     "Normalise counts to probabilities: P(w′|w) = C(w,w′) / C(w). Each row of the matrix sums exactly to 1."),
    ("3️⃣","Apply & Explore","#FF6B9D",
     "Use the table to generate text, predict next words, score sentences, or visualise the chain as a probability graph."),
]):
    with col:
        st.markdown(f"""
        <div style="background:#111827;border:1px solid {clr}22;border-radius:12px;padding:1.1rem;">
          <div style="font-size:1.3rem;margin-bottom:.5rem;">{num}</div>
          <div style="font-family:'Syne',sans-serif;font-weight:700;color:{clr};font-size:.88rem;margin-bottom:.35rem;">{hdr}</div>
          <div style="color:#6B7280;font-size:.76rem;line-height:1.7;">{body}</div>
        </div>""", unsafe_allow_html=True)

st.markdown("""<div class="footer">
  Markov NLP Playground &nbsp;·&nbsp; B.Tech · Data Science · Stochastic Processes &amp; Applications<br>
  <span>Python · Streamlit · Plotly · NetworkX · NLTK · NumPy</span>
</div>""", unsafe_allow_html=True)
