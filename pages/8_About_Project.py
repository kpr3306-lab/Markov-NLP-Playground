import streamlit as st



st.markdown("""
<div class="hero-box">
  <p class="page-title">📘 About This Project</p>
  <p class="page-subtitle">
    Mathematical foundations, algorithms, tech stack, and full academic references for the
    Markov Chain Applications in NLP project.
  </p>
</div>
""", unsafe_allow_html=True)

tab1, tab2, tab3, tab4 = st.tabs(
    ["  📐 Theory  ", "  🛠️ Tech Stack  ", "  📂 Project Structure  ", "  📚 References  "])

# ── Tab 1: Theory ──────────────────────────────────────────────────────────────
with tab1:
    c1, c2 = st.columns(2, gap="medium")

    with c1:
        st.markdown("""
        <div style="background:#111827;border:1px solid rgba(0,245,212,.12);border-radius:12px;padding:1.2rem;margin-bottom:.9rem;">
          <div style="font-family:'Syne',sans-serif;font-weight:700;color:#00F5D4;margin-bottom:.5rem;">The Markov Property</div>
          <div style="font-family:'Space Mono',monospace;font-size:.8rem;color:#CBD5E1;line-height:1.9;">
            P(X<sub>t+1</sub> | X<sub>t</sub>, X<sub>t−1</sub>, …) = P(X<sub>t+1</sub> | X<sub>t</sub>)
          </div>
          <div style="color:#6B7280;font-size:.75rem;margin-top:.5rem;line-height:1.7;">
            The <em>memoryless</em> assumption: the future depends only on the present,
            not the entire history. Enables tractable sequential modeling.
          </div>
        </div>

        <div style="background:#111827;border:1px solid rgba(123,97,255,.15);border-radius:12px;padding:1.2rem;margin-bottom:.9rem;">
          <div style="font-family:'Syne',sans-serif;font-weight:700;color:#A78BFA;margin-bottom:.5rem;">Bigram Probability</div>
          <div style="font-family:'Space Mono',monospace;font-size:.8rem;color:#CBD5E1;line-height:1.9;">
            P(wₙ | wₙ₋₁) = C(wₙ₋₁, wₙ) / C(wₙ₋₁)
          </div>
          <div style="color:#6B7280;font-size:.75rem;margin-top:.5rem;line-height:1.7;">
            Maximum-likelihood estimate of transition probability.
            C(a, b) = count of bigram (a→b) in the corpus.
          </div>
        </div>

        <div style="background:#111827;border:1px solid rgba(255,107,157,.15);border-radius:12px;padding:1.2rem;">
          <div style="font-family:'Syne',sans-serif;font-weight:700;color:#FF6B9D;margin-bottom:.5rem;">Sentence Probability</div>
          <div style="font-family:'Space Mono',monospace;font-size:.8rem;color:#CBD5E1;line-height:1.9;">
            P(w₁…wₙ) ≈ ∏ᵢ P(wᵢ | wᵢ₋₁)
          </div>
          <div style="color:#6B7280;font-size:.75rem;margin-top:.5rem;line-height:1.7;">
            Chain rule under the Markov assumption. Use log-probabilities to avoid
            numerical underflow for long sentences.
          </div>
        </div>
        """, unsafe_allow_html=True)

    with c2:
        st.markdown("""
        <div style="background:#111827;border:1px solid rgba(251,191,36,.15);border-radius:12px;padding:1.2rem;margin-bottom:.9rem;">
          <div style="font-family:'Syne',sans-serif;font-weight:700;color:#FBBF24;margin-bottom:.5rem;">Transition Matrix</div>
          <div style="font-family:'Space Mono',monospace;font-size:.8rem;color:#CBD5E1;line-height:1.9;">
            P is an n×n stochastic matrix<br>
            P[i,j] ≥ 0 &nbsp;·&nbsp; Σⱼ P[i,j] = 1
          </div>
          <div style="color:#6B7280;font-size:.75rem;margin-top:.5rem;line-height:1.7;">
            Encodes all word-to-word transition probabilities.
            Each row is a probability distribution over successor words.
          </div>
        </div>

        <div style="background:#111827;border:1px solid rgba(0,245,212,.12);border-radius:12px;padding:1.2rem;margin-bottom:.9rem;">
          <div style="font-family:'Syne',sans-serif;font-weight:700;color:#00F5D4;margin-bottom:.5rem;">Stationary Distribution</div>
          <div style="font-family:'Space Mono',monospace;font-size:.8rem;color:#CBD5E1;line-height:1.9;">
            π · P = π , &nbsp; πᵢ ≥ 0 , &nbsp; Σᵢπᵢ = 1
          </div>
          <div style="color:#6B7280;font-size:.75rem;margin-top:.5rem;line-height:1.7;">
            For ergodic chains, π is unique and describes long-run visit
            frequencies regardless of starting state (Ergodic Theorem).
          </div>
        </div>

        <div style="background:#111827;border:1px solid rgba(123,97,255,.15);border-radius:12px;padding:1.2rem;">
          <div style="font-family:'Syne',sans-serif;font-weight:700;color:#A78BFA;margin-bottom:.5rem;">Ergodic Theorem</div>
          <div style="font-family:'Space Mono',monospace;font-size:.8rem;color:#CBD5E1;line-height:1.9;">
            lim<sub>t→∞</sub> Pᵢⱼ(t) = πⱼ
          </div>
          <div style="color:#6B7280;font-size:.75rem;margin-top:.5rem;line-height:1.7;">
            An irreducible, aperiodic (ergodic) chain converges to its
            unique stationary distribution from any initial state.
          </div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown('<span class="section-label">ALGORITHMS IMPLEMENTED IN THIS APP</span>', unsafe_allow_html=True)
    algos = [
        ("Markov Chain Training",  "models/markov_chain.py",  "Count bigrams, normalise to P[i,j]. O(N) time over corpus."),
        ("Bigram Text Generation", "models/markov_chain.py",  "Random walk: sample each next word from P(·|current). O(L)."),
        ("Sentence Probability",   "models/markov_chain.py",  "Product of bigram probabilities. O(L) per sentence."),
        ("Transition Matrix",      "pages/5_Transition_Matrix.py", "Build n×n numpy array from the probability dict. O(V²)."),
        ("Stationary Distribution","pages/6_Visualizations.py", "Left eigenvector of P corresponding to eigenvalue 1."),
        ("State Simulator",        "pages/6_Visualizations.py", "Random walk simulation tracking empirical visit frequencies."),
        ("POS Tagging",            "utils/pos_tagger.py",     "NLTK averaged_perceptron_tagger (Penn Treebank); rule-based fallback."),
        ("Word Graph",             "utils/graph_utils.py",    "NetworkX DiGraph + Plotly spring layout with edge weights."),
    ]
    for name, path, desc in algos:
        st.markdown(f"""
        <div style="display:grid;grid-template-columns:2fr 2fr 3fr;gap:.5rem;
                    padding:.55rem 1rem;background:#111827;border-radius:8px;
                    margin-bottom:.4rem;border:1px solid rgba(0,245,212,.06);
                    font-size:.78rem;align-items:center;">
          <span style="color:#00F5D4;font-weight:700;">{name}</span>
          <span style="color:#4B5563;font-family:'Space Mono',monospace;font-size:.7rem;">📄 {path}</span>
          <span style="color:#6B7280;">{desc}</span>
        </div>""", unsafe_allow_html=True)

# ── Tab 2: Tech Stack ──────────────────────────────────────────────────────────
with tab2:
    c1, c2 = st.columns(2, gap="medium")
    with c1:
        st.markdown('<span class="section-label">LIBRARIES & FRAMEWORKS</span>', unsafe_allow_html=True)
        tech = [
            ("🌊","Streamlit ≥ 1.32","Web app framework — multi-page, session state, reactive widgets"),
            ("📊","Plotly ≥ 5.19","Interactive charts: bar, pie, heatmap, scatter, graph traces"),
            ("🔢","NumPy ≥ 1.26","Matrix operations, eigenvector computation for stationary dist."),
            ("🐼","Pandas","DataFrames for transition matrix and POS results display"),
            ("🕸️","NetworkX","DiGraph construction and layout (spring, circular) for word graph"),
            ("🤖","NLTK","averaged_perceptron_tagger for high-accuracy POS tagging"),
            ("🐍","Python 3.11","Core language"),
            ("🔣","Collections","Counter & defaultdict for fast bigram counting"),
        ]
        for icon, name, desc in tech:
            st.markdown(f"""
            <div style="display:flex;align-items:flex-start;gap:.75rem;padding:.55rem 0;
                        border-bottom:1px solid rgba(255,255,255,.04);font-size:.8rem;">
              <span style="font-size:1.2rem;margin-top:.1rem;">{icon}</span>
              <div>
                <span style="color:#E2E8F0;font-weight:600;">{name}</span>
                <div style="color:#6B7280;font-size:.73rem;margin-top:.15rem;">{desc}</div>
              </div>
            </div>""", unsafe_allow_html=True)

    with c2:
        st.markdown('<span class="section-label">DEPLOYMENT</span>', unsafe_allow_html=True)
        st.markdown("""
        <div style="background:#111827;border:1px solid rgba(0,245,212,.1);border-radius:12px;padding:1.1rem;margin-bottom:.9rem;">
          <div style="font-family:'Syne',sans-serif;font-weight:700;color:#00F5D4;margin-bottom:.5rem;">🚀 Run Locally</div>
          <pre style="background:#0d1321;border-radius:8px;padding:.75rem;font-size:.73rem;color:#a6e22e;overflow-x:auto;">git clone &lt;repo-url&gt;
cd markov-nlp-playground
pip install -r requirements.txt
streamlit run app.py</pre>
        </div>
        <div style="background:#111827;border:1px solid rgba(123,97,255,.15);border-radius:12px;padding:1.1rem;margin-bottom:.9rem;">
          <div style="font-family:'Syne',sans-serif;font-weight:700;color:#A78BFA;margin-bottom:.5rem;">☁️ Streamlit Cloud</div>
          <div style="color:#6B7280;font-size:.77rem;line-height:1.75;">
            1. Push to GitHub<br>
            2. Go to <b style="color:#E2E8F0;">share.streamlit.io</b><br>
            3. New App → select repo → <code>app.py</code><br>
            4. Deploy — auto-redeploys on every push
          </div>
        </div>
        <div style="background:#111827;border:1px solid rgba(251,191,36,.12);border-radius:12px;padding:1.1rem;">
          <div style="font-family:'Syne',sans-serif;font-weight:700;color:#FBBF24;margin-bottom:.5rem;">📋 requirements.txt</div>
          <pre style="background:#0d1321;border-radius:8px;padding:.75rem;font-size:.73rem;color:#a6e22e;">streamlit>=1.32.0
plotly>=5.19.0
numpy>=1.26.0
pandas>=2.0.0
networkx>=3.0
nltk>=3.8.0
matplotlib>=3.7.0</pre>
        </div>
        """, unsafe_allow_html=True)

# ── Tab 3: Project Structure ────────────────────────────────────────────────────
with tab3:
    st.markdown('<span class="section-label">FILE TREE</span>', unsafe_allow_html=True)
    st.code("""
markov-nlp-playground/
├── app.py                        ← Router: sidebar navigation + global CSS
├── requirements.txt
├── data/
│   ├── default_corpus.txt        ← Default training corpus
│   └── nlp_training_corpus.txt   ← Larger NLP-focused corpus
├── assets/logo.svg              ← Sidebar logo
├── models/
│   └── markov_chain.py           ← n-th order MarkovChain: train, generate (temperature),
│                                    prob (Laplace), sentence_probability, perplexity
├── pages/
│   ├── 0_Home.py                 ← Live Markov web hero + module cards
│   ├── 1_Training_Data.py        ← Edit / upload corpus, frequency, bigrams, Zipf
│   ├── 2_Text_Generator.py       ← n-gram generation + walk replay on the live web
│   ├── 3_Next_Word_Prediction.py ← Predictive keyboard, entropy, 2-step sunburst
│   ├── 4_Sentence_Probability.py ← Probability chain, smoothing, perplexity ranking
│   ├── 5_Transition_Matrix.py    ← Interactive heatmap + row-sum check
│   ├── 6_Visualizations.py       ← Live web, word graph, simulator, stationary π
│   ├── 7_POS_Tagger.py           ← Part-of-speech tagging
│   └── 8_About_Project.py        ← Theory, tech stack, references (this page)
├── tests/test_markov_chain.py    ← Model unit tests
├── utils/
│   ├── state.py                  ← Shared corpus + cached models
│   ├── style.py                  ← Global CSS, Plotly theme, page helpers
│   ├── live_graph.py             ← Animated force-directed canvas graph
│   ├── graph_utils.py            ← Plotly word-transition graph builder
│   └── pos_tagger.py             ← NLTK + rule-based POS tagger
└── .streamlit/
    └── config.toml               ← Dark theme config
""", language="")

# ── Tab 4: References ──────────────────────────────────────────────────────────
with tab4:
    st.markdown('<span class="section-label">ACADEMIC REFERENCES</span>', unsafe_allow_html=True)

    refs = [
        {
            "num": 1,
            "authors": "Rabiner, L. R.",
            "year": "1989",
            "title": "A Tutorial on Hidden Markov Models and Selected Applications in Speech Recognition",
            "venue": "Proceedings of the IEEE, 77(2), 257–286",
            "url": "https://courses.physics.illinois.edu/ece417/fa2017/rabiner89.pdf",
            "relevance": "Foundational HMM tutorial — transition matrices, Viterbi, Baum-Welch",
            "color": "#00F5D4",
        },
        {
            "num": 2,
            "authors": "Jurafsky, D. & Martin, J. H.",
            "year": "2023",
            "title": "Speech and Language Processing (3rd ed., draft) — Chapter 3: N-gram Language Models",
            "venue": "Stanford University (online draft)",
            "url": "https://web.stanford.edu/~jurafsky/slp3/3.pdf",
            "relevance": "Bigram/trigram models, MLE estimation, smoothing, perplexity",
            "color": "#A78BFA",
        },
        {
            "num": 3,
            "authors": "Jurafsky, D. & Martin, J. H.",
            "year": "2023",
            "title": "Speech and Language Processing — Appendix A: Hidden Markov Models",
            "venue": "Stanford University (online draft)",
            "url": "https://web.stanford.edu/~jurafsky/slp3/A.pdf",
            "relevance": "HMM formulation, forward algorithm, Viterbi decoding",
            "color": "#A78BFA",
        },
        {
            "num": 4,
            "authors": "Manning, C. D. & Schütze, H.",
            "year": "1999",
            "title": "Foundations of Statistical Natural Language Processing",
            "venue": "MIT Press, Cambridge, MA",
            "url": "https://nlp.stanford.edu/fsnlp/",
            "relevance": "Statistical NLP foundations, n-gram models, POS tagging chapter",
            "color": "#FF6B9D",
        },
        {
            "num": 5,
            "authors": "Norris, J. R.",
            "year": "1997",
            "title": "Markov Chains",
            "venue": "Cambridge University Press (Cambridge Series in Statistical and Probabilistic Mathematics)",
            "url": "https://www.statslab.cam.ac.uk/~james/Markov/",
            "relevance": "Rigorous mathematical treatment — ergodicity, stationary distributions, convergence",
            "color": "#FBBF24",
        },
        {
            "num": 6,
            "authors": "Brants, T.",
            "year": "2000",
            "title": "TnT – A Statistical Part-of-Speech Tagger",
            "venue": "Proceedings of ANLP 2000, Seattle, WA",
            "url": "https://aclanthology.org/A00-1031.pdf",
            "relevance": "Probabilistic POS tagger based on second-order HMMs — directly relevant to tagging",
            "color": "#60A5FA",
        },
        {
            "num": 7,
            "authors": "Lafferty, J., McCallum, A. & Pereira, F.",
            "year": "2001",
            "title": "Conditional Random Fields: Probabilistic Models for Segmenting and Labeling Sequence Data",
            "venue": "Proceedings of ICML 2001",
            "url": "https://dl.acm.org/doi/10.5555/645530.655813",
            "relevance": "CRFs as discriminative extension of HMMs — modern sequence labeling",
            "color": "#34D399",
        },
        {
            "num": 8,
            "authors": "NLTK Project",
            "year": "2023",
            "title": "Natural Language Toolkit (NLTK) — Python library for NLP",
            "venue": "nltk.org",
            "url": "https://www.nltk.org/",
            "relevance": "Python library used for averaged_perceptron_tagger in this app",
            "color": "#90A4AE",
        },
        {
            "num": 9,
            "authors": "Shannon, C. E.",
            "year": "1948",
            "title": "A Mathematical Theory of Communication",
            "venue": "Bell System Technical Journal, 27(3), 379–423",
            "url": "https://people.math.harvard.edu/~ctm/home/text/others/shannon/entropy/entropy.pdf",
            "relevance": "Origin of entropy, information theory, and n-gram language modeling concepts",
            "color": "#F97316",
        },
        {
            "num": 10,
            "authors": "Streamlit Inc.",
            "year": "2024",
            "title": "Streamlit Documentation — Build data apps in pure Python",
            "venue": "docs.streamlit.io",
            "url": "https://docs.streamlit.io",
            "relevance": "Framework used for this interactive application",
            "color": "#FF6B9D",
        },
    ]

    for r in refs:
        st.markdown(f"""
        <div style="background:#111827;border:1px solid {r['color']}22;
                    border-left:3px solid {r['color']};border-radius:10px;
                    padding:.9rem 1.2rem;margin-bottom:.6rem;">
          <div style="display:flex;justify-content:space-between;align-items:flex-start;flex-wrap:wrap;gap:.4rem;">
            <div style="flex:1;min-width:200px;">
              <span style="color:{r['color']};font-weight:700;font-size:.72rem;">[{r['num']}]</span>
              &nbsp;
              <span style="color:#94A3B8;font-size:.75rem;">{r['authors']} ({r['year']})</span>
              <div style="color:#E2E8F0;font-weight:600;font-size:.83rem;margin:.25rem 0 .15rem;">
                {r['title']}
              </div>
              <div style="color:#4B5563;font-size:.72rem;font-style:italic;margin-bottom:.3rem;">
                {r['venue']}
              </div>
              <div style="color:#6B7280;font-size:.72rem;">
                💡 {r['relevance']}
              </div>
            </div>
          </div>
          <div style="margin-top:.45rem;">
            <a href="{r['url']}" target="_blank"
               style="color:{r['color']};font-size:.72rem;text-decoration:none;
                      border:1px solid {r['color']}44;padding:2px 10px;border-radius:4px;">
              🔗 Open PDF / Link
            </a>
          </div>
        </div>""", unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("""
    <div style="background:#111827;border:1px solid rgba(0,245,212,.1);border-radius:10px;
                padding:1rem 1.3rem;font-size:.76rem;color:#6B7280;line-height:1.85;">
      <b style="color:#00F5D4;">Citation note:</b> If using this project as a reference in your
      report, cite the primary sources [1]–[5] rather than this application itself.
      All mathematical formulations in this app are derived from Jurafsky &amp; Martin [2][3]
      and Norris [5].
    </div>
    """, unsafe_allow_html=True)

st.markdown("""<div class="footer">📘 About &amp; References &nbsp;·&nbsp; Markov NLP Playground<br>
<span>B.Tech · Data Science · Stochastic Processes &amp; Applications</span></div>""",
unsafe_allow_html=True)
