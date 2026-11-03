import html
import streamlit as st
from collections import Counter
import plotly.graph_objects as go
from models.markov_chain import tokenize
from utils.live_graph import live_graph
from utils.state import corpus, get_model
from utils.style import hero, label, chart, footer, SEQ

hero("✍️", "Markov Text Generator",
     "Pick a seed and walk the chain. Each step samples the next word from P(wₙ | previous words). "
     "Raise the <b>order</b> for more coherent (and more copied) text. Raise the <b>temperature</b> for wilder text.")

bigram = get_model()
word_freq = Counter(tokenize(corpus()))
seeds = [w for w, _ in word_freq.most_common(12) if w in bigram.transitions]

if "start_word" not in st.session_state:
    st.session_state.start_word = seeds[0] if seeds else "the"


def use_seed():
    if st.session_state.seed_pill:
        st.session_state.start_word = st.session_state.seed_pill


label("Quick seed")
st.pills("seed", seeds, key="seed_pill", on_change=use_seed, label_visibility="collapsed")

col_ctrl, col_out = st.columns([1, 2], gap="large")

with col_ctrl:
    label("Settings")
    with st.container(border=True):
        start_word = st.text_input("Start word", key="start_word", placeholder="e.g. the, markov, river…")
        order = st.segmented_control("Chain order", [1, 2, 3], default=1, required=True,
                                     format_func=lambda k: ["Bigram", "Trigram", "4-gram"][k - 1],
                                     help="How many previous words define the state.")
        temperature = st.slider("Temperature", 0.2, 2.0, 1.0, 0.1,
                                help="Weights are p^(1/T): T < 1 favours likely words, T > 1 flattens the distribution.")
        length = st.slider("Words to generate", 5, 60, 20)
        num_variants = st.slider("Variants", 1, 5, 3)
        generate = st.button("🎲 Generate", width="stretch", type="primary")

    label(f'P(next | "{start_word}")')
    probs = bigram.next_word(start_word)
    if probs:
        top = sorted(probs.items(), key=lambda x: x[1])[-10:]
        fig = go.Figure(go.Bar(x=[p for _, p in top], y=[w for w, _ in top], orientation="h",
                               marker=dict(color=[p for _, p in top], colorscale=SEQ),
                               text=[f"{p:.2f}" for _, p in top], textposition="outside",
                               hovertemplate="<b>%{y}</b><br>P = %{x:.4f}<extra></extra>"))
        fig.update_layout(height=len(top) * 26 + 50, margin=dict(r=40, t=10), xaxis=dict(range=[0, 1.15 * top[-1][1]]))
        chart(fig)
    elif start_word:
        st.caption(f'"{start_word}" has no successors in the corpus.')

model = get_model(order)

with col_out:
    label("Generated output")
    if generate:
        out = [model.generate(start_word, length, temperature) for _ in range(num_variants)]
        if out[0] == "Word not found in dataset":
            st.error(f'"{start_word}" is not in the corpus. Try one of: {", ".join(seeds[:8])}')
            st.session_state.pop("gen_results", None)
        else:
            st.session_state.gen_results = out

    results = st.session_state.get("gen_results")
    if results:
        colors = ["#00F5D4", "#A78BFA", "#FF6B9D", "#FBBF24", "#60A5FA"]
        for i, result in enumerate(results):
            c = colors[i % len(colors)]
            words_html = " ".join(f'<span style="animation-delay:{j * 0.05:.2f}s">{html.escape(w)}</span>'
                                  for j, w in enumerate(result.split()))
            st.markdown(f"""
            <div class="card" style="border-color:{c}33;border-left:3px solid {c};margin-bottom:.65rem;">
              <div style="font-size:.6rem;color:{c};font-weight:700;letter-spacing:.12em;margin-bottom:.35rem;">VARIANT {i + 1}</div>
              <div class="reveal" style="font-size:.95rem;line-height:1.95;color:#E2E8F0;">{words_html}</div>
            </div>""", unsafe_allow_html=True)
    else:
        st.markdown("""
        <div class="card" style="border-style:dashed;padding:3rem;text-align:center;color:#64748B;">
          <div style="font-size:1.8rem;margin-bottom:.4rem;">✍️</div>
          <div style="font-size:.82rem;">Pick a seed above, then hit Generate</div>
        </div>""", unsafe_allow_html=True)

if results:
    label("Watch variant 1 walk the chain")
    live_graph(bigram, top_n=25, height=480, path=results[0].split())

with st.expander("📖 How text generation works"):
    st.markdown("""
1. Start at state `s₀` (the last *k* words, where *k* = order).
2. Look up every observed next word and its probability `P(w | s)`.
3. Re-weight by temperature, `p^(1/T)`, then sample one word.
4. Slide the state window forward and repeat.

**Trade-off:** a bigram model wanders freely but loses the thread. A 4-gram model reads
fluently, but on a small corpus it mostly replays the training text, because most
4-word states have only one observed successor.
""")

footer("✍️ Text Generator", "Sampling from P(wₙ | wₙ₋ₖ … wₙ₋₁)")
