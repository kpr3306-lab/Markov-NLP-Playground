import streamlit as st
from models.markov_chain import MarkovChain
from utils.style import load_css
import plotly.graph_objects as go
import math

st.set_page_config(page_title="Sentence Probability · Markov NLP", page_icon="📊", layout="wide")
st.markdown(load_css(), unsafe_allow_html=True)

if "training_text" not in st.session_state:
    with open("data/default_corpus.txt") as f:
        st.session_state.training_text = f.read()

st.markdown("""
<div class="hero-box">
  <p class="page-title">📊 Sentence Probability</p>
  <p class="page-subtitle">
    Compute P(sentence) under the bigram Markov model.
    The joint probability is the product of all consecutive bigram probabilities.
  </p>
</div>
""", unsafe_allow_html=True)

text = st.session_state.training_text
model = MarkovChain()
model.train(text)

col_in, col_ex = st.columns([2, 1], gap="medium")

with col_in:
    st.markdown('<span class="section-label">INPUT SENTENCE</span>', unsafe_allow_html=True)
    sentence = st.text_input("Enter a sentence", value="the cat sat on the mat",
                             label_visibility="collapsed",
                             placeholder="e.g. the dog chased the cat")
    calc_btn = st.button("📊 Calculate Probability", use_container_width=True)

with col_ex:
    st.markdown('<span class="section-label">EXAMPLES</span>', unsafe_allow_html=True)
    examples = [
        "the cat sat on the mat",
        "the dog chased the cat",
        "the mouse ran away",
        "the cat chased the mouse",
        "the dog barked loudly",
        "the dog barked at the cat",
        "the cat looked at the dog",
        "the mouse hid under the table",
    ]
    chosen = st.selectbox("Pick example", ["— choose —"] + examples,
                          label_visibility="collapsed")
    if chosen != "— choose —":
        sentence = chosen

if calc_btn or chosen != "— choose —":
    prob = model.sentence_probability(sentence)
    words_list = sentence.lower().split()

    steps = []
    for i in range(len(words_list) - 1):
        w, nxt = words_list[i], words_list[i + 1]
        p = model.transition_probs.get(w, {}).get(nxt, 0.0)
        steps.append({"from": w, "to": nxt, "prob": p})

    log_prob = math.log(prob) if prob > 0 else float("-inf")

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("P(sentence)",   f"{prob:.8f}" if prob > 0 else "0")
    m2.metric("log P",         f"{log_prob:.3f}" if prob > 0 else "−∞")
    m3.metric("Words",         len(words_list))
    m4.metric("Bigrams",       len(steps))

    if prob == 0:
        zero_pairs = [f"'{s['from']}→{s['to']}'" for s in steps if s["prob"] == 0]
        st.warning(f"⚠️ P = 0 because these bigrams were never seen in training: "
                   f"{', '.join(zero_pairs)}")
    else:
        st.markdown(f"""
        <div class="result-box">
          P("<em>{sentence}</em>") =
          <b style="color:#00F5D4;">{prob:.10f}</b>
          &nbsp;|&nbsp; log P = <b style="color:#A78BFA;">{log_prob:.4f}</b>
        </div>""", unsafe_allow_html=True)

    # Step cards
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown('<span class="section-label">BIGRAM BREAKDOWN</span>', unsafe_allow_html=True)

    n_cols = min(len(steps), 4)
    if n_cols > 0:
        step_cols = st.columns(n_cols)
        for idx, step in enumerate(steps):
            col = step_cols[idx % n_cols]
            clr = "#00F5D4" if step["prob"] > 0 else "#FF6B6B"
            with col:
                st.markdown(f"""
                <div style="background:#111827;border:1px solid {clr}33;
                            border-radius:10px;padding:.8rem;margin-bottom:.5rem;text-align:center;">
                  <div style="font-size:.6rem;color:#4B5563;margin-bottom:.25rem;">STEP {idx+1}</div>
                  <div style="font-size:.88rem;color:#E2E8F0;font-weight:700;">
                    {step['from']} → {step['to']}
                  </div>
                  <div style="font-size:.78rem;color:{clr};font-weight:700;margin-top:.25rem;">
                    P = {step['prob']:.4f}
                  </div>
                </div>""", unsafe_allow_html=True)

    # Bar chart of bigram probabilities
    if steps:
        st.markdown("<br>", unsafe_allow_html=True)
        labels = [f"{s['from']}→{s['to']}" for s in steps]
        pvals  = [s["prob"] for s in steps]
        bar_colors = ["#00F5D4" if p > 0 else "#FF6B6B" for p in pvals]

        fig = go.Figure(go.Bar(
            x=labels, y=pvals,
            marker=dict(color=bar_colors, line=dict(color="rgba(0,0,0,0)")),
            text=[f"{p:.4f}" for p in pvals],
            textposition="outside",
            textfont=dict(color="#94A3B8", size=9),
            hovertemplate="<b>%{x}</b><br>P = %{y:.5f}<extra></extra>",
        ))
        fig.update_layout(
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
            font=dict(family="Space Mono, monospace", color="#E2E8F0", size=10),
            title=dict(text="P(wₙ | wₙ₋₁) for each bigram in sentence",
                       font=dict(color="#00F5D4", size=12)),
            xaxis=dict(tickangle=-30, gridcolor="rgba(255,255,255,.04)"),
            yaxis=dict(title="Probability", gridcolor="rgba(255,255,255,.05)"),
            margin=dict(l=10, r=10, t=45, b=60), height=300,
        )
        st.plotly_chart(fig, use_container_width=True)

    # Comparison ranking
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown('<span class="section-label">SENTENCE RANKING (all corpus sentences)</span>',
                unsafe_allow_html=True)
    corpus_sentences = [s.strip() for s in text.strip().splitlines() if s.strip()]
    ranked = sorted(
        [(s, model.sentence_probability(s)) for s in corpus_sentences],
        key=lambda x: -x[1]
    )
    fig2 = go.Figure(go.Bar(
        x=[p for _, p in ranked],
        y=[s[:50] for s, _ in ranked],
        orientation="h",
        marker=dict(
            color=[p for _, p in ranked],
            colorscale=[[0, "#1a2235"], [0.4, "#7B61FF"], [1.0, "#00F5D4"]],
            showscale=False,
        ),
        text=[f"{p:.6f}" for _, p in ranked],
        textposition="outside",
        textfont=dict(color="#94A3B8", size=8),
        hovertemplate="<b>%{y}</b><br>P = %{x:.7f}<extra></extra>",
    ))
    fig2.update_layout(
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Space Mono, monospace", color="#E2E8F0", size=9),
        xaxis=dict(title="P(sentence)", gridcolor="rgba(255,255,255,.04)"),
        yaxis=dict(gridcolor="rgba(0,0,0,0)", tickfont=dict(size=8)),
        margin=dict(l=10, r=90, t=20, b=10),
        height=max(280, len(ranked) * 28 + 60),
    )
    st.plotly_chart(fig2, use_container_width=True)

with st.expander("📖 Formula"):
    st.markdown(r"""
**Chain rule under Markov assumption:**
```
P(w₁, w₂, …, wₙ) ≈ ∏ᵢ P(wᵢ | wᵢ₋₁)   for i = 2 … n
```
A single **zero bigram** makes the whole product zero (unseen transition).
Use **log probability** for long sentences to avoid numerical underflow:
```
log P = Σᵢ log P(wᵢ | wᵢ₋₁)
```
Higher (less negative) log P → sentence is more "familiar" to the model.
""")

st.markdown("""<div class="footer">📊 Sentence Probability &nbsp;·&nbsp; Markov NLP Playground<br>
<span>P(sentence) = ∏ P(wᵢ | wᵢ₋₁)</span></div>""", unsafe_allow_html=True)
