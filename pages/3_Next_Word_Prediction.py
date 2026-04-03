import streamlit as st
from models.markov_chain import MarkovChain
from utils.style import load_css
import plotly.graph_objects as go
import pandas as pd

st.set_page_config(page_title="Next Word Prediction · Markov NLP", page_icon="🔮", layout="wide")
st.markdown(load_css(), unsafe_allow_html=True)

if "training_text" not in st.session_state:
    with open("data/default_corpus.txt") as f:
        st.session_state.training_text = f.read()

st.markdown("""
<div class="hero-box">
  <p class="page-title">🔮 Next Word Prediction</p>
  <p class="page-subtitle">
    Enter any word from the corpus and see the full probability distribution over
    all possible successor words — P(w′ | w) from the bigram model.
  </p>
</div>
""", unsafe_allow_html=True)

text = st.session_state.training_text
model = MarkovChain()
model.train(text)
all_words = sorted(set(text.lower().split()))

col_in, col_pick = st.columns([2, 1], gap="medium")

with col_in:
    st.markdown('<span class="section-label">INPUT WORD</span>', unsafe_allow_html=True)
    word = st.text_input("Enter a word", value="the", label_visibility="collapsed",
                         placeholder="e.g. the, cat, dog…")
    predict_btn = st.button("🔮 Predict Next Word", use_container_width=True)

with col_pick:
    st.markdown('<span class="section-label">CHOOSE FROM VOCABULARY</span>', unsafe_allow_html=True)
    selected = st.selectbox("Vocabulary", ["— select —"] + all_words,
                            label_visibility="collapsed")
    if selected != "— select —":
        word = selected

if predict_btn or selected != "— select —":
    probs = model.next_word(word)
    if not probs:
        st.error(f'⚠️ "{word}" has no outgoing transitions in this corpus. '
                 f'It may appear only at the very end of a sentence, or not at all.')
    else:
        sorted_probs = sorted(probs.items(), key=lambda x: -x[1])

        m1, m2, m3 = st.columns(3)
        m1.metric("Input Word",       f'"{word}"')
        m2.metric("Possible Successors", len(sorted_probs))
        m3.metric("Top Prediction",   f'"{sorted_probs[0][0]}"')

        tab1, tab2, tab3 = st.tabs(
            ["  📊 Bar Chart  ", "  🥧 Pie Chart  ", "  📋 Full Table  "])

        with tab1:
            top_n = min(len(sorted_probs), 15)
            display = sorted_probs[:top_n]
            fig = go.Figure(go.Bar(
                x=[p for _, p in display],
                y=[w for w, _ in display],
                orientation="h",
                marker=dict(
                    color=[p for _, p in display],
                    colorscale=[[0, "#1a2235"], [0.3, "#7B61FF"], [1.0, "#00F5D4"]],
                    showscale=True,
                    colorbar=dict(
                        tickfont=dict(color="#94A3B8", size=9),
                        title=dict(text="P", font=dict(color="#00F5D4", size=10)),
                        thickness=12,
                    ),
                ),
                text=[f"{p:.4f}" for _, p in display],
                textposition="outside",
                textfont=dict(color="#94A3B8", size=9),
                hovertemplate=f"<b>%{{y}}</b><br>P(· | '{word}') = <b>%{{x:.5f}}</b><extra></extra>",
            ))
            fig.update_layout(
                paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                font=dict(family="Space Mono, monospace", color="#E2E8F0", size=10),
                title=dict(text=f"P(w | '{word}') — top {top_n}",
                           font=dict(color="#00F5D4", size=12)),
                xaxis=dict(title="Probability", gridcolor="rgba(255,255,255,.04)",
                           tickfont=dict(size=9)),
                yaxis=dict(gridcolor="rgba(0,0,0,0)", tickfont=dict(size=10)),
                margin=dict(l=10, r=90, t=45, b=10),
                height=max(280, top_n * 28 + 60),
            )
            st.plotly_chart(fig, use_container_width=True)

        with tab2:
            top8 = sorted_probs[:8]
            colors = ["#00F5D4","#7B61FF","#FF6B9D","#FBBF24",
                      "#60A5FA","#34D399","#F97316","#A78BFA"]
            fig2 = go.Figure(go.Pie(
                labels=[w for w, _ in top8],
                values=[p for _, p in top8],
                marker=dict(colors=colors[:len(top8)],
                            line=dict(color="#0A0E1A", width=2)),
                textfont=dict(size=11, family="Space Mono"),
                hole=0.42,
                hovertemplate="<b>%{label}</b><br>P = %{value:.4f} (%{percent})<extra></extra>",
            ))
            fig2.update_layout(
                paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                font=dict(family="Space Mono, monospace", color="#E2E8F0", size=10),
                legend=dict(font=dict(size=10, color="#9CA3AF"), bgcolor="rgba(0,0,0,0)"),
                annotations=[dict(text=f'"{word}"', x=0.5, y=0.5,
                                  font=dict(size=13, color="#00F5D4"), showarrow=False)],
                margin=dict(l=10, r=10, t=20, b=10), height=360,
            )
            st.plotly_chart(fig2, use_container_width=True)

        with tab3:
            df = pd.DataFrame(sorted_probs, columns=["Next Word", "Probability"])
            df.index = df.index + 1
            df["Probability"] = df["Probability"].apply(lambda x: f"{x:.6f}")
            st.dataframe(df, use_container_width=True, height=min(400, len(df)*35+60))

        top_word, top_prob = sorted_probs[0]
        st.markdown(f"""
        <div class="result-box">
          After <b>"{word}"</b>, the most likely next word is
          <b style="color:#00F5D4;">"{top_word}"</b> with probability
          <b style="color:#A78BFA;">{top_prob:.4f}</b>
          ({top_prob*100:.1f}% of all transitions from "{word}").
        </div>""", unsafe_allow_html=True)

with st.expander("📖 Formula"):
    st.markdown("""
**Bigram probability:**
```
P(wₙ | wₙ₋₁) = C(wₙ₋₁, wₙ) / C(wₙ₋₁)
```
- `C(wₙ₋₁, wₙ)` = number of times `wₙ` appeared right after `wₙ₋₁` in the corpus
- `C(wₙ₋₁)` = total times `wₙ₋₁` appeared as a non-final word
- The result is a probability distribution — all values sum to **1.0**
""")

st.markdown("""<div class="footer">🔮 Next Word Prediction &nbsp;·&nbsp; Markov NLP Playground<br>
<span>P(wₙ | wₙ₋₁) = C(wₙ₋₁, wₙ) / C(wₙ₋₁)</span></div>""", unsafe_allow_html=True)
