import streamlit as st
from models.markov_chain import MarkovChain
from utils.style import load_css
import plotly.graph_objects as go
import math
import re

st.set_page_config(page_title="Sentence Probability · Markov NLP",
                   page_icon="📊", layout="wide")
st.markdown(load_css(), unsafe_allow_html=True)

if "training_text" not in st.session_state:
    with open("data/default_corpus.txt") as f:
        st.session_state.training_text = f.read()

st.markdown("""
<div class="hero-box">
  <p class="page-title">📊 Sentence Probability</p>
  <p class="page-subtitle">
    Compute P(sentence) under the bigram Markov model — the product of all
    consecutive bigram probabilities. Examples update automatically with
    your training corpus.
  </p>
</div>
""", unsafe_allow_html=True)

text = st.session_state.training_text
model = MarkovChain()
model.train(text)


# ── Dynamic example extractor ──────────────────────────────────────────────────
def extract_examples(corpus: str, n: int = 8, max_words: int = 10) -> list[str]:
    """
    Split corpus into individual sentences, take the first max_words words
    of each, lowercase, strip punctuation.  Returns up to n examples that
    are guaranteed to contain at least one trained bigram.
    """
    # Split on sentence-ending punctuation boundaries
    raw_sentences = re.split(r"(?<=[.!?])\s+", corpus)
    examples = []
    seen = set()
    for sent in raw_sentences:
        words = sent.strip().rstrip(".,!?;:").split()
        if len(words) < 4:
            continue
        fragment = " ".join(words[:max_words]).lower().strip(".,!?;:")
        if fragment in seen:
            continue
        seen.add(fragment)
        # Keep only if at least one trained bigram exists in fragment
        fwords = fragment.split()
        has_bigram = any(
            model.transition_probs.get(fwords[i], {}).get(fwords[i + 1], 0) > 0
            for i in range(len(fwords) - 1)
        )
        if has_bigram:
            examples.append(fragment)
        if len(examples) >= n:
            break
    return examples if examples else ["enter a sentence from your corpus"]


dynamic_examples = extract_examples(text, n=8, max_words=10)

# ── Input row ──────────────────────────────────────────────────────────────────
col_in, col_ex = st.columns([2, 1], gap="medium")

with col_in:
    st.markdown('<span class="section-label">INPUT SENTENCE</span>',
                unsafe_allow_html=True)
    default_val = dynamic_examples[0] if dynamic_examples else ""
    sentence = st.text_input(
        "sentence_input",
        value=default_val,
        label_visibility="collapsed",
        placeholder="Type or pick an example →",
    )
    calc_btn = st.button("📊 Calculate Probability", use_container_width=True)

with col_ex:
    st.markdown('<span class="section-label">EXAMPLES FROM YOUR CORPUS</span>',
                unsafe_allow_html=True)
    chosen = st.selectbox(
        "Pick example",
        ["— choose —"] + dynamic_examples,
        label_visibility="collapsed",
        help="These sentences are extracted live from your current training corpus.",
    )
    if chosen != "— choose —":
        sentence = chosen

# ── Compute & display ──────────────────────────────────────────────────────────
if calc_btn or chosen != "— choose —":
    prob = model.sentence_probability(sentence)
    words_list = sentence.lower().split()

    steps = []
    for i in range(len(words_list) - 1):
        w, nxt = words_list[i], words_list[i + 1]
        p = model.transition_probs.get(w, {}).get(nxt, 0.0)
        steps.append({"from": w, "to": nxt, "prob": p})

    log_prob = math.log(prob) if prob > 0 else float("-inf")

    # ── Metrics ────────────────────────────────────────────────────────────────
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("P(sentence)",  f"{prob:.8f}" if prob > 0 else "0")
    m2.metric("log P",        f"{log_prob:.3f}" if prob > 0 else "−∞")
    m3.metric("Words",        len(words_list))
    m4.metric("Bigrams",      len(steps))

    if prob == 0:
        zero_pairs = [f"'{s['from']}→{s['to']}'"
                      for s in steps if s["prob"] == 0]
        st.warning(
            f"⚠️ P = 0 because these bigrams were never seen in training: "
            f"{', '.join(zero_pairs)}"
        )
    else:
        st.markdown(f"""
        <div class="result-box">
          P("<em>{sentence}</em>") =
          <b style="color:#00F5D4;">{prob:.10f}</b>
          &nbsp;|&nbsp; log P = <b style="color:#A78BFA;">{log_prob:.4f}</b>
        </div>""", unsafe_allow_html=True)

    # ── Bigram step cards ──────────────────────────────────────────────────────
    if steps:
        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown('<span class="section-label">BIGRAM BREAKDOWN</span>',
                    unsafe_allow_html=True)

        n_cols = min(len(steps), 4)
        step_cols = st.columns(n_cols)
        for idx, step in enumerate(steps):
            clr = "#00F5D4" if step["prob"] > 0 else "#FF6B6B"
            with step_cols[idx % n_cols]:
                st.markdown(f"""
                <div style="background:#111827;border:1px solid {clr}33;
                            border-radius:10px;padding:.8rem;
                            margin-bottom:.5rem;text-align:center;">
                  <div style="font-size:.6rem;color:#4B5563;margin-bottom:.25rem;">
                    STEP {idx+1}
                  </div>
                  <div style="font-size:.88rem;color:#E2E8F0;font-weight:700;">
                    {step['from']} → {step['to']}
                  </div>
                  <div style="font-size:.78rem;color:{clr};font-weight:700;
                              margin-top:.25rem;">
                    P = {step['prob']:.4f}
                  </div>
                </div>""", unsafe_allow_html=True)

    # ── Per-bigram bar chart ────────────────────────────────────────────────────
    if steps:
        st.markdown("<br>", unsafe_allow_html=True)
        labels = [f"{s['from']}→{s['to']}" for s in steps]
        pvals  = [s["prob"] for s in steps]
        bar_colors = ["#00F5D4" if p > 0 else "#FF6B6B" for p in pvals]

        fig = go.Figure(go.Bar(
            x=labels, y=pvals,
            marker=dict(color=bar_colors,
                        line=dict(color="rgba(0,0,0,0)")),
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
            xaxis=dict(tickangle=-30,
                       gridcolor="rgba(255,255,255,.04)"),
            yaxis=dict(title="Probability",
                       gridcolor="rgba(255,255,255,.05)"),
            margin=dict(l=10, r=10, t=45, b=60), height=300,
        )
        st.plotly_chart(fig, use_container_width=True)

    # ── Dynamic sentence ranking ───────────────────────────────────────────────
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown(
        '<span class="section-label">SENTENCE RANKING (from your corpus)</span>',
        unsafe_allow_html=True,
    )

    # Extract individual sentences from the corpus for ranking
    rank_sentences = extract_examples(text, n=12, max_words=12)
    ranked = sorted(
        [(s, model.sentence_probability(s)) for s in rank_sentences],
        key=lambda x: -x[1],
    )

    # Filter to show only those with non-zero probability
    ranked_nonzero = [(s, p) for s, p in ranked if p > 0]
    ranked_zero    = [(s, p) for s, p in ranked if p == 0]
    ranked_display = ranked_nonzero + ranked_zero

    if ranked_display:
        fig2 = go.Figure(go.Bar(
            x=[p for _, p in ranked_display],
            y=[s[:55] + ("…" if len(s) > 55 else "")
               for s, _ in ranked_display],
            orientation="h",
            marker=dict(
                color=[p for _, p in ranked_display],
                colorscale=[[0, "#1a2235"], [0.4, "#7B61FF"], [1.0, "#00F5D4"]],
                showscale=False,
                line=dict(color="rgba(0,0,0,0)"),
            ),
            text=[f"{p:.2e}" if p > 0 else "0" for _, p in ranked_display],
            textposition="outside",
            textfont=dict(color="#94A3B8", size=8),
            hovertemplate="<b>%{y}</b><br>P = %{x:.2e}<extra></extra>",
        ))
        fig2.update_layout(
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
            font=dict(family="Space Mono, monospace", color="#E2E8F0", size=9),
            xaxis=dict(title="P(sentence)",
                       gridcolor="rgba(255,255,255,.04)"),
            yaxis=dict(gridcolor="rgba(0,0,0,0)",
                       tickfont=dict(size=8)),
            margin=dict(l=10, r=90, t=20, b=10),
            height=max(280, len(ranked_display) * 30 + 60),
        )
        st.plotly_chart(fig2, use_container_width=True)
    else:
        st.info("No sentence fragments with non-zero probability found "
                "in the current corpus.")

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
<span>P(sentence) = ∏ P(wᵢ | wᵢ₋₁) — examples auto-update from your corpus</span></div>""",
unsafe_allow_html=True)
