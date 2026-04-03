import streamlit as st
from utils.style import load_css
from utils.pos_tagger import pos_tag, get_tag_color, get_tag_description, get_tag_category, TAG_INFO
from collections import Counter
import plotly.graph_objects as go

st.set_page_config(page_title="POS Tagger · Markov NLP", page_icon="🏷️", layout="wide")
st.markdown(load_css(), unsafe_allow_html=True)

st.markdown("""
<div class="hero-box">
  <p class="page-title">🏷️ Part-of-Speech Tagger</p>
  <p class="page-subtitle">
    Assigns grammatical roles — Noun, Verb, Adjective, etc. — to every word in your
    sentence using Penn Treebank tags. Uses NLTK's averaged perceptron tagger when
    available, with a comprehensive rule-based fallback.
  </p>
</div>
""", unsafe_allow_html=True)

# ── Sidebar: tag legend ────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown('<span class="section-label">POS TAG LEGEND</span>', unsafe_allow_html=True)
    for cat_name, cat_tags in [
        ("Content Words", ["NN","NNS","NNP","NNPS","VB","VBD","VBG","VBN","VBP","VBZ",
                           "JJ","JJR","JJS","RB","RBR","RBS"]),
        ("Function Words", ["DT","PRP","PRP$","IN","TO","CC","MD","WDT","WP","WRB"]),
        ("Other",          ["CD","UH","FW","."]),
    ]:
        st.markdown(f'<div style="font-size:.65rem;color:#6B7280;letter-spacing:.12em;'
                    f'text-transform:uppercase;margin:.7rem 0 .3rem;">{cat_name}</div>',
                    unsafe_allow_html=True)
        for t in cat_tags:
            if t in TAG_INFO:
                color = TAG_INFO[t][2]
                desc  = TAG_INFO[t][0]
                st.markdown(f"""
                <div style="display:flex;align-items:center;gap:.5rem;margin:.2rem 0;">
                  <span style="background:{color}22;color:{color};border:1px solid {color}55;
                               border-radius:4px;font-size:.62rem;padding:1px 7px;
                               font-weight:700;min-width:42px;text-align:center;">{t}</span>
                  <span style="color:#6B7280;font-size:.72rem;">{desc}</span>
                </div>""", unsafe_allow_html=True)

# ── Example sentences ──────────────────────────────────────────────────────────
EXAMPLES = [
    "The quick brown fox jumps over the lazy dog",
    "Natural language processing is a fascinating field",
    "She sells sea shells by the sea shore",
    "Deep learning models have revolutionized artificial intelligence",
    "The Viterbi algorithm finds the most probable hidden state sequence",
    "Markov chains model sequential data using transition probabilities",
    "The cat sat on the mat and looked at the dog",
    "He quickly ran to the store and bought some milk",
    "Beautiful flowers bloomed in the garden during spring",
    "The students studied hard for their stochastic processes exam",
]

col_in, col_eg = st.columns([3, 1], gap="medium")
with col_in:
    st.markdown('<span class="section-label">INPUT SENTENCE</span>', unsafe_allow_html=True)
    sentence = st.text_input(
        "sentence", value="The quick brown fox jumps over the lazy dog",
        label_visibility="collapsed",
        placeholder="Type any English sentence…",
    )
with col_eg:
    st.markdown('<span class="section-label">TRY AN EXAMPLE</span>', unsafe_allow_html=True)
    chosen = st.selectbox("Examples", ["— pick one —"] + EXAMPLES,
                          label_visibility="collapsed")
    if chosen != "— pick one —":
        sentence = chosen

# ── Tag ────────────────────────────────────────────────────────────────────────
if sentence.strip():
    tagged = pos_tag(sentence)

    # ── Tagged tokens display ──────────────────────────────────────────────────
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown('<span class="section-label">TAGGED OUTPUT</span>', unsafe_allow_html=True)

    tagged_html = (
        '<div style="display:flex;flex-wrap:wrap;gap:14px;padding:1.4rem;'
        'background:#111827;border:1px solid rgba(0,245,212,.12);border-radius:12px;">'
    )
    for word, tag in tagged:
        color = get_tag_color(tag)
        tagged_html += f"""
        <div style="display:flex;flex-direction:column;align-items:center;gap:4px;">
          <span style="font-size:1rem;font-weight:600;color:#E2E8F0;">{word}</span>
          <span style="background:{color}22;color:{color};border:1px solid {color}55;
                       border-radius:4px;font-size:.62rem;padding:2px 8px;font-weight:700;">
            {tag}
          </span>
        </div>"""
    tagged_html += "</div>"
    st.markdown(tagged_html, unsafe_allow_html=True)

    # ── Metrics ────────────────────────────────────────────────────────────────
    st.markdown("<br>", unsafe_allow_html=True)
    tag_counts = Counter(t for _, t in tagged)
    nouns  = sum(v for k, v in tag_counts.items() if k.startswith('NN'))
    verbs  = sum(v for k, v in tag_counts.items() if k.startswith('VB'))
    adjs   = sum(v for k, v in tag_counts.items() if k.startswith('JJ'))
    others = len(tagged) - nouns - verbs - adjs

    m1,m2,m3,m4,m5 = st.columns(5)
    m1.metric("Words Tagged", len(tagged))
    m2.metric("Nouns (NN*)",  nouns)
    m3.metric("Verbs (VB*)",  verbs)
    m4.metric("Adjectives",   adjs)
    m5.metric("Unique Tags",  len(tag_counts))

    # ── Charts ─────────────────────────────────────────────────────────────────
    tab1, tab2, tab3 = st.tabs(
        ["  📊 Tag Distribution  ", "  🔤 Word–Tag Pairs  ", "  🎨 Category Breakdown  "])

    with tab1:
        sorted_tags = sorted(tag_counts.items(), key=lambda x: -x[1])
        colors_list = [get_tag_color(t) for t, _ in sorted_tags]

        fig_bar = go.Figure(go.Bar(
            x=[c for _,c in sorted_tags],
            y=[f"{t}  ({get_tag_description(t)})" for t,_ in sorted_tags],
            orientation="h",
            marker=dict(color=colors_list, line=dict(color="rgba(0,0,0,0)")),
            text=[str(c) for _,c in sorted_tags],
            textposition="outside",
            textfont=dict(color="#94A3B8", size=9),
            hovertemplate="<b>%{y}</b><br>Count: %{x}<extra></extra>",
        ))
        fig_bar.update_layout(
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
            font=dict(family="Space Mono, monospace", color="#E2E8F0", size=10),
            xaxis=dict(title="Count", gridcolor="rgba(255,255,255,.04)"),
            yaxis=dict(gridcolor="rgba(0,0,0,0)", tickfont=dict(size=9)),
            margin=dict(l=10,r=50,t=20,b=10),
            height=max(260, len(sorted_tags)*30+60),
        )
        st.plotly_chart(fig_bar, use_container_width=True)

    with tab2:
        rows_html = """
        <div style="background:#111827;border:1px solid rgba(0,245,212,.1);
                    border-radius:10px;overflow:hidden;">
          <div style="display:grid;grid-template-columns:2rem 3fr 2fr 3fr;
                      padding:.5rem 1rem;border-bottom:1px solid rgba(0,245,212,.1);
                      font-size:.65rem;color:#4B5563;font-weight:700;letter-spacing:.1em;">
            <span>#</span><span>WORD</span><span>TAG</span><span>DESCRIPTION</span>
          </div>"""
        for i, (word, tag) in enumerate(tagged):
            color = get_tag_color(tag)
            bg = "rgba(0,245,212,.015)" if i % 2 == 0 else "transparent"
            rows_html += f"""
          <div style="display:grid;grid-template-columns:2rem 3fr 2fr 3fr;
                      padding:.35rem 1rem;border-bottom:1px solid rgba(255,255,255,.03);
                      font-size:.8rem;background:{bg};align-items:center;">
            <span style="color:#374151;">{i+1}</span>
            <span style="color:#E2E8F0;font-weight:600;">{word}</span>
            <span style="color:{color};font-weight:700;font-size:.72rem;">{tag}</span>
            <span style="color:#6B7280;font-size:.72rem;">{get_tag_description(tag)}</span>
          </div>"""
        rows_html += "</div>"
        st.markdown(rows_html, unsafe_allow_html=True)

    with tab3:
        cat_totals = Counter(get_tag_category(t) for _, t in tagged)
        cat_colors = {"Content":"#00F5D4","Function":"#7B61FF",
                      "Punct":"#90A4AE","Other":"#FBBF24"}
        fig_pie = go.Figure(go.Pie(
            labels=list(cat_totals.keys()),
            values=list(cat_totals.values()),
            marker=dict(
                colors=[cat_colors.get(k,"#E0E0E0") for k in cat_totals],
                line=dict(color="#0A0E1A", width=2),
            ),
            hole=0.42,
            textfont=dict(size=11, family="Space Mono"),
            hovertemplate="<b>%{label}</b><br>%{value} words (%{percent})<extra></extra>",
        ))
        fig_pie.update_layout(
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
            font=dict(family="Space Mono, monospace", color="#E2E8F0", size=10),
            legend=dict(font=dict(size=10,color="#9CA3AF"),bgcolor="rgba(0,0,0,0)"),
            margin=dict(l=10,r=10,t=20,b=10), height=320,
        )
        st.plotly_chart(fig_pie, use_container_width=True)

with st.expander("📖 About POS Tagging & Penn Treebank Tags"):
    st.markdown("""
**Part-of-speech (POS) tagging** assigns a grammatical label to each word based on its
syntactic role in the sentence.

**This app uses:**
- ✅ **NLTK `averaged_perceptron_tagger`** (if installed) — trained on Penn Treebank,
  highly accurate (~97% on news text)
- 🔁 **Rule-based fallback** — uses suffix patterns, closed-class lists, and
  contextual heuristics when NLTK is unavailable

**Common Penn Treebank tags:**

| Tag | Meaning | Example |
|-----|---------|---------|
| NN / NNS | Noun sing./plural | dog / dogs |
| VB / VBZ / VBD | Verb base/3sg/past | run / runs / ran |
| JJ / JJR / JJS | Adj / comparative / superlative | fast / faster / fastest |
| RB | Adverb | quickly |
| DT | Determiner | the, a, an |
| IN | Preposition / Subordinating conj. | in, of, because |
| PRP / PRP$ | Personal / Possessive pronoun | he, she / his, her |
| NNP / NNPS | Proper noun | London, Beatles |
| MD | Modal | can, will, should |
| CC | Coordinating conjunction | and, but, or |

**Note:** For non-standard sentences or highly technical language,
accuracy may vary — especially with the rule-based fallback.
""")

st.markdown("""<div class="footer">🏷️ POS Tagger &nbsp;·&nbsp; Markov NLP Playground<br>
<span>Penn Treebank tags via NLTK averaged_perceptron_tagger</span></div>""",
unsafe_allow_html=True)
