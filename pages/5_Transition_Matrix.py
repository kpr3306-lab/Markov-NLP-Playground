import streamlit as st
from models.markov_chain import MarkovChain
from utils.style import load_css
import plotly.graph_objects as go
import numpy as np
import pandas as pd
from collections import Counter

st.set_page_config(page_title="Transition Matrix · Markov NLP", page_icon="📈", layout="wide")
st.markdown(load_css(), unsafe_allow_html=True)

if "training_text" not in st.session_state:
    with open("data/default_corpus.txt") as f:
        st.session_state.training_text = f.read()

st.markdown("""
<div class="hero-box">
  <p class="page-title">📈 Transition Probability Matrix</p>
  <p class="page-subtitle">
    The complete stochastic matrix P where each entry P[i,j] = P(wⱼ | wᵢ).
    Every row sums to 1.0. Hover any cell to see the exact probability.
  </p>
</div>
""", unsafe_allow_html=True)

text = st.session_state.training_text
model = MarkovChain()
model.train(text)

col_ctrl, col_info = st.columns([1, 2], gap="medium")

with col_ctrl:
    st.markdown('<span class="section-label">OPTIONS</span>', unsafe_allow_html=True)
    all_words_with_trans = sorted(model.transition_probs.keys())
    max_cap = min(25, len(all_words_with_trans))
    max_words = st.slider("Words to display", 4, max_cap, min(12, max_cap))
    colorscale_name = st.selectbox("Colour scheme",
                                   ["Teal → Purple", "Blue tones", "Plasma", "Viridis"])
    show_vals = st.checkbox("Show values in cells", value=True)

with col_info:
    st.markdown('<span class="section-label">MATRIX PROPERTIES</span>', unsafe_allow_html=True)
    st.markdown("""
    <div style="background:#111827;border:1px solid rgba(123,97,255,.2);border-radius:12px;
                padding:1rem 1.4rem;font-family:'Space Mono',monospace;font-size:.8rem;">
      <div style="color:#A78BFA;font-weight:700;margin-bottom:.35rem;">Stochastic Matrix P</div>
      <div style="color:#CBD5E1;">P[i, j] = P(wⱼ | wᵢ) = C(wᵢ, wⱼ) / C(wᵢ)</div>
      <div style="color:#6B7280;font-size:.72rem;margin-top:.35rem;">
        P[i,j] ≥ 0 &nbsp;·&nbsp; Σⱼ P[i,j] = 1 &nbsp;·&nbsp; 0 = transition never observed
      </div>
    </div>""", unsafe_allow_html=True)

# Build matrix using top frequent words
word_freq = Counter(text.lower().split())
top_words = [w for w, _ in word_freq.most_common(max_words)
             if w in model.transition_probs][:max_words]

n = len(top_words)
mat = np.zeros((n, n))
idx = {w: i for i, w in enumerate(top_words)}
for i, wi in enumerate(top_words):
    for wj, p in model.transition_probs.get(wi, {}).items():
        if wj in idx:
            mat[i][idx[wj]] = p

# Colorscale map
cs_map = {
    "Teal → Purple": [[0,"#0A0E1A"],[0.25,"#0d2d3a"],[0.55,"#005f73"],[0.8,"#00B4D8"],[1.0,"#00F5D4"]],
    "Blue tones":    [[0,"#0A0E1A"],[1,"#60A5FA"]],
    "Plasma":        "Plasma",
    "Viridis":       "Viridis",
}
cs = cs_map[colorscale_name]

st.markdown("<br>", unsafe_allow_html=True)
st.markdown('<span class="section-label">INTERACTIVE HEATMAP — hover any cell for exact value</span>',
            unsafe_allow_html=True)

fig = go.Figure(data=go.Heatmap(
    z=mat, x=top_words, y=top_words,
    colorscale=cs,
    text=np.round(mat, 2) if show_vals else None,
    texttemplate="%{text}" if show_vals else "",
    textfont={"size": 8, "color": "white"},
    hovertemplate="From: <b>%{y}</b><br>To: <b>%{x}</b><br>P = <b>%{z:.4f}</b><extra></extra>",
    colorbar=dict(
        tickfont=dict(color="#94A3B8", size=9),
        title=dict(text="P", font=dict(color="#00F5D4", size=11)),
        thickness=14,
    ),
))
fig.update_layout(
    paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
    font=dict(family="Space Mono, monospace", color="#E2E8F0", size=10),
    xaxis=dict(title="To (next word)", tickfont=dict(size=9),
               gridcolor="rgba(255,255,255,.03)"),
    yaxis=dict(title="From (current word)", tickfont=dict(size=9),
               gridcolor="rgba(255,255,255,.03)"),
    margin=dict(l=10, r=20, t=20, b=10),
    height=min(580, n * 38 + 90),
)
st.plotly_chart(fig, use_container_width=True)

# Row sum validation
st.markdown('<span class="section-label">ROW SUM VALIDATION (each row should = 1.0)</span>',
            unsafe_allow_html=True)
row_sums = mat.sum(axis=1)
fig2 = go.Figure(go.Bar(
    x=top_words, y=row_sums,
    marker=dict(
        color=["#00F5D4" if abs(s - 1.0) < 0.01 else "#FF6B6B" for s in row_sums],
        line=dict(color="rgba(0,0,0,0)"),
    ),
    text=[f"{s:.3f}" for s in row_sums],
    textposition="outside",
    textfont=dict(color="#94A3B8", size=9),
    hovertemplate="<b>%{x}</b><br>Row sum = %{y:.4f}<extra></extra>",
))
fig2.add_hline(y=1.0, line=dict(color="#FF6B6B", dash="dot", width=1.5),
               annotation_text="Expected = 1.0",
               annotation_font=dict(color="#FF6B6B", size=10))
fig2.update_layout(
    paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
    font=dict(family="Space Mono, monospace", color="#E2E8F0", size=10),
    yaxis=dict(range=[0, 1.4], gridcolor="rgba(255,255,255,.04)"),
    xaxis=dict(gridcolor="rgba(0,0,0,0)"),
    margin=dict(l=10, r=10, t=20, b=10), height=220,
)
st.plotly_chart(fig2, use_container_width=True)

st.info("ℹ️ Rows may sum to less than 1 here because we only display the top N words — "
        "some probability mass flows to words outside the displayed set.")

with st.expander("📋 Raw Probability Table"):
    df = pd.DataFrame(mat, index=top_words, columns=top_words).round(4)
    st.dataframe(df, use_container_width=True)

st.markdown("""<div class="footer">📈 Transition Matrix &nbsp;·&nbsp; Markov NLP Playground<br>
<span>Stochastic matrix P — P[i,j] = P(wⱼ | wᵢ)</span></div>""", unsafe_allow_html=True)
