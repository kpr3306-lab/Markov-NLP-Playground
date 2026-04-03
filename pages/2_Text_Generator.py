import streamlit as st
from models.markov_chain import MarkovChain
from utils.style import load_css
from collections import Counter
import plotly.graph_objects as go

st.set_page_config(page_title="Text Generator · Markov NLP", page_icon="✍️", layout="wide")
st.markdown(load_css(), unsafe_allow_html=True)

# ── Pill-button CSS fix ────────────────────────────────────────────────────────
# Uses :has() to scope pill styles only to the seed-pill section.
# div:has(#pill-anchor) is the element-container holding the anchor marker;
# its immediate next sibling is the stHorizontalBlock containing the pill buttons.
st.markdown("""
<style>
div:has(> #pill-anchor) + div .stButton > button,
div:has(> #pill-anchor) + div [data-testid="stHorizontalBlock"] .stButton > button {
    background: rgba(0,245,212,.08) !important;
    color: #00F5D4 !important;
    border: 1px solid rgba(0,245,212,.28) !important;
    border-radius: 999px !important;
    padding: .22rem .9rem !important;
    font-size: .72rem !important;
    font-weight: 700 !important;
    letter-spacing: .07em !important;
    box-shadow: none !important;
    transform: none !important;
    white-space: nowrap !important;
}
div:has(> #pill-anchor) + div .stButton > button:hover {
    background: rgba(0,245,212,.2) !important;
    border-color: #00F5D4 !important;
    box-shadow: 0 0 8px rgba(0,245,212,.25) !important;
    transform: none !important;
}
</style>
""", unsafe_allow_html=True)

if "training_text" not in st.session_state:
    with open("data/default_corpus.txt") as f:
        st.session_state.training_text = f.read()

st.markdown("""
<div class="hero-box">
  <p class="page-title">✍️ Markov Text Generator</p>
  <p class="page-subtitle">
    Choose a start word and walk the Markov chain: at each step the next word is
    sampled from P(wₙ | wₙ₋₁) — the learned bigram probabilities.
  </p>
</div>
""", unsafe_allow_html=True)

text = st.session_state.training_text
model = MarkovChain()
model.train(text)

word_freq = Counter(text.lower().split())
quick_seeds = [w for w, _ in word_freq.most_common(10)]

if "start_word" not in st.session_state:
    st.session_state.start_word = quick_seeds[0] if quick_seeds else "the"

# ── Quick-seed pills ───────────────────────────────────────────────────────────
st.markdown('<span class="section-label">QUICK SEED — tap to use as start word</span>',
            unsafe_allow_html=True)

# Invisible anchor marker — CSS :has() targets the NEXT sibling (the columns block)
st.markdown('<span id="pill-anchor" style="display:none"></span>', unsafe_allow_html=True)

# Render pills HORIZONTALLY in one row of columns
pill_cols = st.columns(len(quick_seeds))
for col, seed_word in zip(pill_cols, quick_seeds):
    with col:
        if st.button(seed_word, key=f"pill_{seed_word}", use_container_width=True):
            st.session_state.start_word = seed_word

st.markdown("<div style='height:.4rem'></div>", unsafe_allow_html=True)

# ── Settings + Output ──────────────────────────────────────────────────────────
col_ctrl, col_out = st.columns([1, 2], gap="medium")

with col_ctrl:
    st.markdown('<span class="section-label">SETTINGS</span>', unsafe_allow_html=True)
    st.markdown('<div style="background:#111827;border:1px solid rgba(0,245,212,.1);border-radius:12px;padding:1.1rem;">', unsafe_allow_html=True)

    start_word = st.text_input(
        "Start word",
        value=st.session_state.start_word,
        placeholder="e.g. the, cat, dog…",
    )
    st.session_state.start_word = start_word

    length = st.slider("Words to generate", 5, 40, 15)
    num_variants = st.slider("Number of variants", 1, 5, 3)
    generate = st.button("🎲 Generate Text", use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown('<span class="section-label">TOP VOCABULARY</span>', unsafe_allow_html=True)
    total_count = sum(word_freq.values())
    st.markdown('<div style="background:#111827;border:1px solid rgba(0,245,212,.1);border-radius:10px;padding:.85rem;">', unsafe_allow_html=True)
    for w, c in word_freq.most_common(8):
        pct = c / total_count * 100
        st.markdown(f"""
        <div style="margin-bottom:.4rem;">
          <div style="display:flex;justify-content:space-between;font-size:.72rem;margin-bottom:2px;">
            <span style="color:#CBD5E1;">{w}</span>
            <span style="color:#6B7280;">{c}×</span>
          </div>
          <div style="background:#1a2235;border-radius:3px;height:5px;">
            <div style="width:{pct:.1f}%;background:linear-gradient(90deg,#00F5D4,#7B61FF);height:5px;border-radius:3px;"></div>
          </div>
        </div>""", unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

with col_out:
    st.markdown('<span class="section-label">GENERATED OUTPUT</span>', unsafe_allow_html=True)

    if generate:
        sw = start_word.lower().strip()
        if sw not in model.transitions:
            avail = ", ".join(sorted(model.transitions.keys())[:12])
            st.error(f'⚠️ "{start_word}" not found in corpus.\n\nAvailable: {avail}…')
        else:
            colors = ["#00F5D4","#A78BFA","#FF6B9D","#FBBF24","#60A5FA"]
            for i in range(num_variants):
                result = model.generate(sw, length)
                c = colors[i % len(colors)]
                st.markdown(f"""
                <div style="background:#111827;border:1px solid {c}33;border-left:3px solid {c};
                            border-radius:12px;padding:1rem 1.3rem;margin-bottom:.65rem;">
                  <div style="font-size:.6rem;color:{c};font-weight:700;letter-spacing:.12em;margin-bottom:.35rem;">VARIANT {i+1}</div>
                  <div style="font-size:.9rem;line-height:1.95;color:#CBD5E1;">{result}</div>
                </div>""", unsafe_allow_html=True)
    else:
        st.markdown("""
        <div style="background:#111827;border:1px dashed rgba(0,245,212,.18);border-radius:12px;
                    padding:2.5rem;text-align:center;color:#374151;">
          <div style="font-size:1.8rem;margin-bottom:.4rem;">✍️</div>
          <div style="font-size:.82rem;">Pick a seed word above or type one, then click Generate</div>
        </div>""", unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown(f'<span class="section-label">P(next word | "{start_word}")</span>',
                unsafe_allow_html=True)
    probs = model.next_word(start_word)
    if probs:
        top_probs = sorted(probs.items(), key=lambda x: -x[1])[:12]
        fig = go.Figure(go.Bar(
            x=[p for _,p in top_probs], y=[w for w,_ in top_probs],
            orientation="h",
            marker=dict(color=[p for _,p in top_probs],
                        colorscale=[[0,"#1a2235"],[0.4,"#7B61FF"],[1,"#00F5D4"]],
                        showscale=False),
            text=[f"{p:.3f}" for _,p in top_probs], textposition="outside",
            textfont=dict(color="#94A3B8", size=9),
            hovertemplate="<b>%{y}</b><br>P = %{x:.4f}<extra></extra>",
        ))
        fig.update_layout(
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
            font=dict(family="Space Mono, monospace", color="#E2E8F0", size=10),
            xaxis=dict(title="Probability", gridcolor="rgba(255,255,255,.04)", tickfont=dict(size=9)),
            yaxis=dict(gridcolor="rgba(0,0,0,0)", tickfont=dict(size=10)),
            margin=dict(l=10,r=70,t=10,b=10), height=min(360, len(top_probs)*30+60),
        )
        st.plotly_chart(fig, use_container_width=True)
    elif start_word:
        st.info(f'"{start_word}" has no transitions — try a word from the vocabulary.')

with st.expander("📖 How Text Generation Works"):
    st.markdown("""
**Algorithm (bigram Markov chain):**
1. Start at the chosen word — state `s₀`
2. Look up all possible next words and their probabilities `P(w | s₀)`
3. Sample one word according to those probabilities → new state `s₁`
4. Repeat from step 2 for `length − 1` more steps

**Formula — at each step:**
```
P(wₜ | wₜ₋₁) = C(wₜ₋₁, wₜ) / C(wₜ₋₁)
```
`C(·)` = co-occurrence count from the training corpus.

Multiple variants use the same distribution but different random samples.
""")

st.markdown("""<div class="footer">✍️ Text Generator &nbsp;·&nbsp; Markov NLP Playground<br>
<span>Sampling from P(wₙ | wₙ₋₁)</span></div>""", unsafe_allow_html=True)
