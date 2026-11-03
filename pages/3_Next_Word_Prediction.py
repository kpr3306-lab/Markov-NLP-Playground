import html
import math
import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from models.markov_chain import tokenize
from utils.state import get_model
from utils.style import hero, label, chart, footer, SEQ

hero("⌨️", "Next Word Prediction",
     "A predictive keyboard powered only by P(w′ | w). Tap suggestions to build a sentence, "
     "and inspect the full distribution behind each one.")

model = get_model()
st.session_state.setdefault("kb_text", "the")


def append(word):
    st.session_state.kb_text = f"{st.session_state.kb_text.rstrip()} {word}".strip()


def autocomplete(n):
    toks = tokenize(st.session_state.kb_text)
    if toks and toks[-1] in model.transitions:
        append(" ".join(model.generate(toks[-1], n + 1).split()[1:]))


st.markdown("""<style>
.st-key-suggest button{background:#1a2235!important;color:#E2E8F0!important;border:1px solid rgba(0,245,212,.25)!important;
  font-family:'Space Mono',monospace!important;font-weight:400!important;}
.st-key-suggest button:hover{border-color:#00F5D4!important;color:#00F5D4!important;}
</style>""", unsafe_allow_html=True)

label("Type a phrase")
with st.container(border=True):
    st.text_input("phrase", key="kb_text", label_visibility="collapsed", placeholder="start typing…")
    toks = tokenize(st.session_state.kb_text)
    word = toks[-1] if toks else ""
    probs = model.next_word(word)
    ranked = sorted(probs.items(), key=lambda x: -x[1])

    with st.container(key="suggest", horizontal=True):
        for w, p in ranked[:3]:
            st.button(f"{w}  ·  {p:.0%}", key=f"sg_{w}", on_click=append, args=(w,))
        st.button("✨ +5 words", on_click=autocomplete, args=(5,), disabled=not ranked)
        st.button("⌫ Clear", on_click=lambda: st.session_state.update(kb_text=""))
    if word and not ranked:
        st.caption(f'"{html.escape(word)}" has no observed successors, so the chain is stuck. Try a different word.')

if ranked:
    entropy = -sum(p * math.log2(p) for _, p in ranked)
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Current state", f'"{word}"')
    m2.metric("Possible successors", len(ranked))
    m3.metric("Top prediction", f'"{ranked[0][0]}"', f"{ranked[0][1]:.0%}", delta_color="off")
    m4.metric("Entropy", f"{entropy:.2f} bits",
              help="H = −Σ p·log₂p. 0 bits means the next word is certain; "
                   "log₂(n) bits means all n successors are equally likely.")

    tab1, tab2, tab3 = st.tabs(["📊 Distribution", "🌀 Two-step cascade", "📋 Full table"])

    with tab1:
        top = ranked[:15][::-1]
        fig = go.Figure(go.Bar(x=[p for _, p in top], y=[w for w, _ in top], orientation="h",
                               marker=dict(color=[p for _, p in top], colorscale=SEQ),
                               text=[f"{p:.3f}" for _, p in top], textposition="outside",
                               hovertemplate=f"<b>%{{y}}</b><br>P(· | {html.escape(word)}) = %{{x:.4f}}<extra></extra>"))
        fig.update_layout(height=max(240, len(top) * 26 + 50), margin=dict(r=50),
                          xaxis=dict(title="Probability", range=[0, ranked[0][1] * 1.18]))
        chart(fig)

    with tab2:
        # Ring 1: P(w1 | word). Ring 2: joint P(w1, w2 | word) = P(w1 | word) · P(w2 | w1)
        ids, labels, parents, values = [word], [word], [""], [sum(p for _, p in ranked[:6])]
        for w1, p1 in ranked[:6]:
            ids.append(w1); labels.append(w1); parents.append(word); values.append(p1)
            for w2, p2 in sorted(model.next_word(w1).items(), key=lambda x: -x[1])[:5]:
                ids.append(f"{w1}/{w2}"); labels.append(w2); parents.append(w1); values.append(p1 * p2)
        fig2 = go.Figure(go.Sunburst(ids=ids, labels=labels, parents=parents, values=values,
                                     branchvalues="total", insidetextorientation="radial",
                                     marker=dict(colors=values, colorscale=SEQ, line=dict(color="#0A0E1A", width=1.5)),
                                     hovertemplate="<b>%{label}</b><br>P = %{value:.4f}<extra></extra>"))
        fig2.update_layout(height=460, margin=dict(t=10, b=10))
        chart(fig2)
        st.caption("Inner ring: the next word. Outer ring: the word after that. Each wedge's area is the joint probability "
                   "of that two-word continuation, which is the Markov chain's two-step transition P².")

    with tab3:
        df = pd.DataFrame(ranked, columns=["Next word", "Probability"])
        df.index += 1
        st.dataframe(df, width="stretch", height=min(400, len(df) * 35 + 40),
                     column_config={"Probability": st.column_config.ProgressColumn(
                         format="%.4f", min_value=0, max_value=1)})

with st.expander("📖 Formula"):
    st.markdown("""
```
P(wₙ | wₙ₋₁) = C(wₙ₋₁, wₙ) / C(wₙ₋₁)
```
- `C(wₙ₋₁, wₙ)`: how many times `wₙ` directly followed `wₙ₋₁` in the corpus
- `C(wₙ₋₁)`: how many times `wₙ₋₁` was followed by anything
- The values form a probability distribution that sums to **1.0**
""")

footer("⌨️ Next Word Prediction", "P(wₙ | wₙ₋₁) = C(wₙ₋₁, wₙ) / C(wₙ₋₁)")
