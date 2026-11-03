import html
import math
import re
import streamlit as st
import plotly.graph_objects as go
from models.markov_chain import tokenize
from utils.state import corpus, get_model
from utils.style import hero, label, chart, footer, SEQ

hero("📊", "Sentence Probability",
     "Score a sentence as the product of its bigram probabilities. Turn on <b>Laplace smoothing</b> "
     "so unseen transitions don't zero everything out, and compare sentences fairly with <b>perplexity</b>.")

model = get_model()


def extract_examples(text, n=8, max_words=10):
    """Up to n corpus sentence fragments that contain at least one trained bigram."""
    examples = []
    for sent in re.split(r"(?<=[.!?])\s+", text):
        words = tokenize(sent)[:max_words]
        frag = " ".join(words)
        if len(words) >= 4 and frag not in examples and any(
                model.prob(a, b) > 0 for a, b in zip(words, words[1:])):
            examples.append(frag)
        if len(examples) >= n:
            break
    return examples or ["enter a sentence from your corpus"]


examples = extract_examples(corpus())
st.session_state.setdefault("sentence", examples[0])


def pick_example():
    if st.session_state.example:
        st.session_state.sentence = st.session_state.example


col_in, col_ex = st.columns([2, 1], gap="medium")
with col_in:
    label("Input sentence")
    st.text_input("sentence", key="sentence", label_visibility="collapsed", placeholder="Type a sentence…")
with col_ex:
    label("Examples from your corpus")
    st.selectbox("example", examples, index=None, key="example", on_change=pick_example,
                 placeholder="Pick an example…", label_visibility="collapsed")

alpha = st.select_slider("Laplace smoothing α", [0.0, 0.01, 0.1, 0.5, 1.0], value=0.0,
                         help="P = (C(w, w′) + α) / (C(w) + α·|V|). With α = 0 any unseen bigram makes P(sentence) = 0.")

sentence = st.session_state.sentence
words = tokenize(sentence)
steps = [(a, b, model.prob(a, b, alpha)) for a, b in zip(words, words[1:])]

if not steps:
    st.info("Enter at least two words.")
    st.stop()

prob = math.prod(p for *_, p in steps)
log_prob = sum(math.log10(p) for *_, p in steps) if prob > 0 else float("-inf")
unseen = [(a, b) for a, b, _ in steps if model.prob(a, b) == 0]

m1, m2, m3, m4 = st.columns(4)
m1.metric("P(sentence)", f"{prob:.3e}" if prob > 0 else "0")
m2.metric("log₁₀ P", f"{log_prob:.2f}" if prob > 0 else "−∞")
m3.metric("Perplexity", f"{model.perplexity(sentence, alpha or 1.0):,.1f}",
          help="exp(−mean ln P) with smoothing (α=1 if α is 0). It's length-normalised, so lower means more familiar.")
m4.metric("Unseen bigrams", f"{len(unseen)} / {len(steps)}")

# ── Probability chain: each arrow coloured by its transition probability ──────
label("Transition chain")


def heat(p):
    # log-scaled: 1e-4 → red, 1 → teal
    t = 0 if p <= 0 else min(1, max(0, 1 + math.log10(p) / 4))
    return f"hsl({int(t * 170)},90%,60%)"


parts = [f'<span class="tok">{html.escape(words[0])}</span>']
for a, b, p in steps:
    c = heat(p)
    parts.append(f'<span class="arc" style="color:{c}">{p:.3f}<i style="background:{c}"></i></span>'
                 f'<span class="tok" style="border-color:{c}55">{html.escape(b)}</span>')
st.markdown(f'<div class="card chain">{"".join(parts)}</div>', unsafe_allow_html=True)
if unseen and not alpha:
    st.warning("P = 0 because these bigrams never occur in the corpus: "
               + ", ".join(f"'{a} → {b}'" for a, b in unseen) + ". Try smoothing.")

tab1, tab2 = st.tabs(["📉 Per-bigram log P", "🏆 Corpus ranking"])

with tab1:
    fig = go.Figure(go.Bar(x=[f"{a}→{b}" for a, b, _ in steps],
                           y=[math.log10(p) if p > 0 else None for *_, p in steps],
                           marker=dict(color=[heat(p) for *_, p in steps]),
                           customdata=[p for *_, p in steps],
                           hovertemplate="<b>%{x}</b><br>P = %{customdata:.5f}<extra></extra>"))
    fig.update_layout(yaxis_title="log₁₀ P(wᵢ | wᵢ₋₁)", xaxis_tickangle=-30, height=300)
    chart(fig)
    st.caption("Bars closer to 0 are near-certain transitions. Unseen bigrams without smoothing have no bar.")

with tab2:
    ranked = sorted(((s, model.perplexity(s)) for s in extract_examples(corpus(), n=12, max_words=12)),
                    key=lambda x: x[1], reverse=True)
    fig2 = go.Figure(go.Bar(x=[pp for _, pp in ranked], y=[s[:55] + ("…" if len(s) > 55 else "") for s, _ in ranked],
                            orientation="h", marker=dict(color=[-pp for _, pp in ranked], colorscale=SEQ),
                            text=[f"{pp:.1f}" for _, pp in ranked], textposition="outside",
                            hovertemplate="<b>%{y}</b><br>Perplexity %{x:.2f}<extra></extra>"))
    fig2.update_layout(xaxis_title="Perplexity (lower = more predictable)", height=len(ranked) * 30 + 60,
                       margin=dict(r=50), yaxis=dict(tickfont=dict(size=9)))
    chart(fig2)

with st.expander("📖 Formula"):
    st.markdown(r"""
**Chain rule under the Markov assumption:** `P(w₁ … wₙ) ≈ ∏ P(wᵢ | wᵢ₋₁)`

**Laplace (add-α) smoothing:** `P(w′ | w) = (C(w, w′) + α) / (C(w) + α·|V|)`

**Perplexity:** `PP = exp(−(1/N) Σ ln P(wᵢ | wᵢ₋₁))`, the effective number of equally likely
choices per word. It doesn't depend on length, so it's the fair way to compare sentences.
""")

footer("📊 Sentence Probability", "P(sentence) = ∏ P(wᵢ | wᵢ₋₁) · perplexity · Laplace smoothing")
