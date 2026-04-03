import streamlit as st
from utils.style import load_css
from collections import Counter
import plotly.graph_objects as go

st.set_page_config(page_title="Training Data · Markov NLP", page_icon="📂", layout="wide")
st.markdown(load_css(), unsafe_allow_html=True)

if "training_text" not in st.session_state:
    with open("data/default_corpus.txt") as f:
        st.session_state.training_text = f.read()

st.markdown("""
<div class="hero-box">
  <p class="page-title">📂 Training Dataset</p>
  <p class="page-subtitle">Edit the corpus here and click <b>Save &amp; Retrain</b> to commit.
  All modules automatically use the updated text.</p>
</div>
""", unsafe_allow_html=True)

col_edit, col_info = st.columns([3, 1], gap="medium")

with col_edit:
    st.markdown('<span class="section-label">CORPUS EDITOR</span>', unsafe_allow_html=True)

    # ── KEY FIX ────────────────────────────────────────────────────────────────
    # Do NOT give this text_area a key.
    # Without a key, value=session_state.training_text is authoritative on every
    # rerun — so Reset (which updates training_text + reruns) works correctly,
    # and Save reads the edited content via the return value of st.text_area().
    edited_text = st.text_area(
        "corpus_editor",
        value=st.session_state.training_text,
        height=320,
        label_visibility="collapsed",
    )

    bcol1, bcol2, bcol3 = st.columns([2, 2, 1])

    with bcol1:
        if st.button("💾 Save & Retrain", use_container_width=True):
            st.session_state.training_text = edited_text
            st.success("✅ Corpus saved — all modules now use the updated text.")

    with bcol2:
        if st.button("↺ Reset to Default", use_container_width=True):
            with open("data/default_corpus.txt") as f:
                st.session_state.training_text = f.read()
            # No rerun needed — no key means value= is picked up automatically
            st.info("🔄 Reset to default corpus.")
            st.rerun()

    with bcol3:
        st.download_button(
            "⬇ Export",
            data=st.session_state.training_text,
            file_name="corpus.txt",
            mime="text/plain",
            use_container_width=True,
        )

with col_info:
    st.markdown('<span class="section-label">TIPS</span>', unsafe_allow_html=True)
    st.markdown("""
    <div style="background:#111827;border:1px solid rgba(0,245,212,.1);
                border-radius:12px;padding:1rem;font-size:.77rem;color:#6B7280;line-height:1.85;">
      <div style="color:#00F5D4;font-weight:700;margin-bottom:.4rem;">✏️ Good corpus tips</div>
      • One sentence per line<br>
      • Repeat common words often<br>
      • More text → richer transitions<br>
      • Text is auto-lowercased<br><br>
      <div style="color:#A78BFA;font-weight:700;margin-bottom:.4rem;">📤 Upload a .txt file</div>
      Load a corpus directly from your device below.
    </div>
    """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    uploaded = st.file_uploader("Upload .txt corpus", type=["txt"],
                                label_visibility="collapsed")
    if uploaded is not None:
        content = uploaded.read().decode("utf-8")
        st.session_state.training_text = content
        st.success(f"✅ Loaded {len(content.split())} words from '{uploaded.name}'")
        st.rerun()

# ── Stats always from saved corpus ────────────────────────────────────────────
st.markdown("<br>", unsafe_allow_html=True)
st.markdown('<span class="section-label">CORPUS STATISTICS</span>', unsafe_allow_html=True)

saved = st.session_state.training_text
words = saved.lower().split()
sentences = [s.strip() for s in saved.strip().splitlines() if s.strip()]
bigrams = [(words[i], words[i+1]) for i in range(len(words)-1)]

m1, m2, m3, m4 = st.columns(4)
m1.metric("Total Words",    f"{len(words):,}")
m2.metric("Unique Words",   f"{len(set(words)):,}")
m3.metric("Sentences",      f"{len(sentences):,}")
m4.metric("Unique Bigrams", f"{len(set(bigrams)):,}")

st.markdown("<br>", unsafe_allow_html=True)
tab1, tab2 = st.tabs(["  📊 Word Frequency  ", "  🔗 Top Bigrams  "])

with tab1:
    freq = Counter(words)
    top_words = freq.most_common(15)
    fig = go.Figure(go.Bar(
        x=[w for w,_ in top_words], y=[c for _,c in top_words],
        marker=dict(color=[c for _,c in top_words],
                    colorscale=[[0,"#1a2235"],[0.4,"#7B61FF"],[1,"#00F5D4"]],
                    showscale=False, line=dict(color="rgba(0,0,0,0)")),
        text=[str(c) for _,c in top_words], textposition="outside",
        textfont=dict(color="#94A3B8", size=10),
        hovertemplate="<b>%{x}</b><br>Count: %{y}<extra></extra>",
    ))
    fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                      font=dict(family="Space Mono, monospace", color="#E2E8F0", size=10),
                      xaxis=dict(gridcolor="rgba(255,255,255,.04)"),
                      yaxis=dict(title="Count", gridcolor="rgba(255,255,255,.05)"),
                      margin=dict(l=10,r=10,t=20,b=10), height=300)
    st.plotly_chart(fig, use_container_width=True)

with tab2:
    bigram_freq = Counter(bigrams)
    top_bg = bigram_freq.most_common(12)
    fig2 = go.Figure(go.Bar(
        x=[c for _,c in top_bg], y=[f"{a} → {b}" for (a,b),_ in top_bg],
        orientation="h",
        marker=dict(color=[c for _,c in top_bg],
                    colorscale=[[0,"#1a2235"],[0.5,"#7B61FF"],[1,"#00F5D4"]],
                    showscale=False),
        text=[str(c) for _,c in top_bg], textposition="outside",
        textfont=dict(color="#94A3B8", size=9),
        hovertemplate="<b>%{y}</b><br>Count: %{x}<extra></extra>",
    ))
    fig2.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                       font=dict(family="Space Mono, monospace", color="#E2E8F0", size=10),
                       xaxis=dict(title="Count", gridcolor="rgba(255,255,255,.04)"),
                       yaxis=dict(gridcolor="rgba(0,0,0,0)", tickfont=dict(size=9)),
                       margin=dict(l=10,r=60,t=20,b=10), height=340)
    st.plotly_chart(fig2, use_container_width=True)

st.markdown("""<div class="footer">📂 Training Dataset &nbsp;·&nbsp; Markov NLP Playground<br>
<span>Save &amp; Retrain → all modules update automatically</span></div>""",
unsafe_allow_html=True)
