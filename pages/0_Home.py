import streamlit as st
from models.markov_chain import tokenize
from utils.live_graph import live_graph
from utils.state import corpus, get_model
from utils.style import label, footer

model = get_model()
words = tokenize(corpus())

live_graph(model, top_n=38, height=520, overlay="""
  <div class="eyebrow">B.Tech · Data Science · Stochastic Processes</div>
  <h1>Language as a<br>random walk.</h1>
  <p>Every word is a <b>state</b>. Every next word is a <b>probabilistic transition</b>.
  The glowing walker below is sampling this corpus's Markov chain live, and writing as it goes.</p>
""")

# ── Corpus at a glance ─────────────────────────────────────────────────────────
st.markdown("<div style='height:.6rem'></div>", unsafe_allow_html=True)
m1, m2, m3, m4 = st.columns(4)
m1.metric("Tokens", f"{len(words):,}")
m2.metric("States (vocab)", f"{len(model.vocab):,}")
m3.metric("Observed transitions", f"{sum(len(p) for p in model.transition_probs.values()):,}")
m4.metric("Avg. branching", f"{sum(len(p) for p in model.transition_probs.values()) / max(len(model.transition_probs), 1):.2f}",
          help="Average number of distinct words that can follow a word.")

st.markdown("""
<div class="card" style="display:flex;align-items:center;gap:1.2rem;flex-wrap:wrap;margin:1.2rem 0 1.6rem;">
  <div style="font-size:1.5rem;">📐</div>
  <div>
    <div style="font-family:'Syne',sans-serif;font-size:.82rem;font-weight:700;color:#A78BFA;margin-bottom:.2rem;">The Markov Property</div>
    <div style="font-size:.8rem;color:#CBD5E1;">
      P(X<sub>t+1</sub> | X<sub>t</sub>, X<sub>t−1</sub>, …) = P(X<sub>t+1</sub> | X<sub>t</sub>)
      &nbsp;→&nbsp;<span style="color:#00F5D4;font-weight:700;">the next word depends only on the current word</span>
    </div>
  </div>
</div>""", unsafe_allow_html=True)

# ── Modules ────────────────────────────────────────────────────────────────────
label("Modules")
modules = [
    ("📂", "Training Data", "Load, edit or upload the corpus every module learns from.", "pages/1_Training_Data.py"),
    ("✍️", "Text Generator", "Walk the chain to write new sentences. Tune order and temperature.", "pages/2_Text_Generator.py"),
    ("⌨️", "Next Word", "A predictive keyboard driven purely by P(w′ | w).", "pages/3_Next_Word_Prediction.py"),
    ("📊", "Sentence Probability", "Score sentences with smoothing, log-probability and perplexity.", "pages/4_Sentence_Probability.py"),
    ("🧮", "Transition Matrix", "The stochastic matrix P[i, j] = P(wⱼ | wᵢ) as a heatmap.", "pages/5_Transition_Matrix.py"),
    ("🕸️", "Visualizations", "Live web, random-walk simulator and the stationary distribution π.", "pages/6_Visualizations.py"),
    ("🏷️", "POS Tagger", "Tag every word with its grammatical role.", "pages/7_POS_Tagger.py"),
    ("📘", "About", "Theory, algorithms, tech stack and references.", "pages/8_About_Project.py"),
]
for row in (modules[:4], modules[4:]):
    for col, (icon, title, desc, path) in zip(st.columns(4, gap="medium"), row):
        with col:
            st.markdown(f'<div class="module-card"><span class="card-icon">{icon}</span>'
                        f'<h3>{title}</h3><p>{desc}</p></div>', unsafe_allow_html=True)
            st.page_link(path, label="Open →", width="stretch")
    st.markdown("<div style='height:.6rem'></div>", unsafe_allow_html=True)

# ── How it works ───────────────────────────────────────────────────────────────
label("How the model works")
for col, (num, hdr, clr, body) in zip(st.columns(3, gap="medium"), [
    ("01", "Count", "#00F5D4", "Slide over the corpus and count every consecutive pair (wᵢ, wᵢ₊₁)."),
    ("02", "Normalise", "#A78BFA", "P(w′ | w) = C(w, w′) / C(w). Each row of the transition matrix sums to 1."),
    ("03", "Walk", "#FF6B9D", "Sample, predict, score or visualise. Every module is a different walk through the same chain."),
]):
    col.markdown(f"""
    <div class="card" style="border-color:{clr}33;">
      <div style="font-family:'Syne',sans-serif;font-size:1.6rem;font-weight:800;color:{clr}55;">{num}</div>
      <div style="font-family:'Syne',sans-serif;font-weight:700;color:{clr};font-size:.92rem;margin:.2rem 0 .35rem;">{hdr}</div>
      <div style="color:#94A3B8;font-size:.76rem;line-height:1.7;">{body}</div>
    </div>""", unsafe_allow_html=True)

footer("🧠 Home", "Python · Streamlit · Plotly · NetworkX · NLTK · NumPy")
