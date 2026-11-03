import streamlit as st
from collections import Counter
import plotly.graph_objects as go
from models.markov_chain import tokenize
from utils.state import corpus, default_corpus
from utils.style import hero, label, chart, footer, SEQ

hero("📂", "Training Dataset",
     "Edit the corpus and click <b>Save &amp; Retrain</b>. Every module learns from this text.")

col_edit, col_info = st.columns([3, 1], gap="medium")

with col_edit:
    label("Corpus editor")
    # No key on purpose: value= stays authoritative, so Reset/Upload show up immediately
    edited_text = st.text_area("corpus_editor", value=corpus(), height=320, label_visibility="collapsed")
    b1, b2, b3 = st.columns([2, 2, 1])
    if b1.button("💾 Save & Retrain", width="stretch", type="primary"):
        st.session_state.training_text = edited_text
        st.toast("Corpus saved. All modules now use the updated text.", icon="✅")
        st.rerun()
    if b2.button("↺ Reset to Default", width="stretch"):
        st.session_state.training_text = default_corpus()
        st.toast("Reset to the default corpus.", icon="🔄")
        st.rerun()
    b3.download_button("⬇ Export", data=corpus(), file_name="corpus.txt", mime="text/plain", width="stretch")

with col_info:
    label("Tips")
    st.markdown("""
    <div class="card" style="font-size:.77rem;color:#94A3B8;line-height:1.85;">
      <div style="color:#00F5D4;font-weight:700;margin-bottom:.4rem;">✏️ Good corpus tips</div>
      • More text → richer transitions<br>
      • Repetition creates strong edges<br>
      • Case and punctuation are ignored<br><br>
      <div style="color:#A78BFA;font-weight:700;margin-bottom:.4rem;">📤 Upload a .txt file</div>
      Replace the corpus with a file from your device.
    </div>""", unsafe_allow_html=True)
    uploaded = st.file_uploader("Upload .txt corpus", type=["txt"], label_visibility="collapsed")
    # The uploader keeps its file across reruns: only load each file once, or rerun loops forever
    if uploaded is not None and st.session_state.get("_uploaded_id") != uploaded.file_id:
        st.session_state._uploaded_id = uploaded.file_id
        st.session_state.training_text = uploaded.read().decode("utf-8", errors="replace")
        st.toast(f"Loaded {len(tokenize(st.session_state.training_text)):,} words from '{uploaded.name}'", icon="✅")
        st.rerun()

# ── Stats from the saved corpus ────────────────────────────────────────────────
st.markdown("<br>", unsafe_allow_html=True)
label("Corpus statistics")
saved = corpus()
words = tokenize(saved)
bigrams = list(zip(words, words[1:]))
sentences = [s for s in saved.replace("!", ".").replace("?", ".").split(".") if s.strip()]

m1, m2, m3, m4 = st.columns(4)
m1.metric("Total Words", f"{len(words):,}")
m2.metric("Unique Words", f"{len(set(words)):,}")
m3.metric("Sentences", f"{len(sentences):,}")
m4.metric("Unique Bigrams", f"{len(set(bigrams)):,}")

tab1, tab2, tab3 = st.tabs(["📊 Word Frequency", "🔗 Top Bigrams", "📉 Zipf's Law"])
freq = Counter(words)

with tab1:
    top = freq.most_common(20)
    fig = go.Figure(go.Bar(x=[w for w, _ in top], y=[c for _, c in top],
                           marker=dict(color=[c for _, c in top], colorscale=SEQ),
                           text=[c for _, c in top], textposition="outside",
                           hovertemplate="<b>%{x}</b><br>Count: %{y}<extra></extra>"))
    fig.update_layout(yaxis_title="Count", height=320)
    chart(fig)

with tab2:
    top_bg = Counter(bigrams).most_common(12)[::-1]
    fig2 = go.Figure(go.Bar(x=[c for _, c in top_bg], y=[f"{a} → {b}" for (a, b), _ in top_bg],
                            orientation="h", marker=dict(color=[c for _, c in top_bg], colorscale=SEQ),
                            text=[c for _, c in top_bg], textposition="outside",
                            hovertemplate="<b>%{y}</b><br>Count: %{x}<extra></extra>"))
    fig2.update_layout(xaxis_title="Count", height=360, margin=dict(r=40))
    chart(fig2)

with tab3:
    counts = sorted(freq.values(), reverse=True)
    fig3 = go.Figure(go.Scatter(x=list(range(1, len(counts) + 1)), y=counts, mode="markers",
                                marker=dict(size=5, color="#A78BFA", opacity=.75),
                                hovertemplate="Rank %{x}<br>Count %{y}<extra></extra>"))
    fig3.update_layout(xaxis=dict(type="log", title="Rank (log)"), yaxis=dict(type="log", title="Frequency (log)"),
                       height=320)
    chart(fig3)
    st.caption("Natural language roughly follows Zipf's law: frequency ∝ 1 / rank, a straight line on log–log axes. "
               "That long tail is why most words have only one or two observed successors.")

footer("📂 Training Dataset", "Save &amp; Retrain → all modules update automatically")
