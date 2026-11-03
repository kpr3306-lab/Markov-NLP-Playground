# 🧠 Markov Chain NLP Playground

**B.Tech · Data Science · Stochastic Processes & Applications**

An interactive Streamlit app that treats language as a random walk: every word is a
state, and every next word is a probabilistic transition learned from a corpus.

![Home page: live Markov web with a walker sampling the chain](img1.png)

## 🚀 Run locally

```bash
pip install -r requirements.txt
streamlit run app.py          # → http://localhost:8501
python tests/test_markov_chain.py   # model unit tests
```

NLTK data for the POS tagger downloads automatically on first use. When you're
offline, the tagger falls back to a rule-based one.

## ✨ What's inside

| Page | Highlights |
|------|------------|
| 🏠 Home | **Live Markov web**: a force-directed graph with flowing probability particles and a walker that samples the chain in real time |
| 📂 Training Data | Edit or upload a corpus · word / bigram frequency · Zipf's-law plot |
| ✍️ Text Generator | Bigram / trigram / 4-gram chains · temperature sampling · replays the generated walk on the live web |
| ⌨️ Next Word Prediction | Predictive keyboard · entropy of P(w′\|w) · two-step continuation sunburst |
| 📊 Sentence Probability | Probability-coloured transition chain · Laplace smoothing · log P · perplexity ranking |
| 🧮 Transition Matrix | Interactive heatmap · row-sum (stochasticity) check |
| 🕸️ Visualizations | Live web · static Plotly graph · random-walk simulator · stationary distribution π and its convergence |
| 🏷️ POS Tagger | NLTK perceptron tagger with a rule-based fallback |
| 📘 About | Theory, algorithms, tech stack, references |

## 📂 Structure

```
app.py                  ← router (st.navigation) + global CSS
assets/logo.svg
data/default_corpus.txt
models/markov_chain.py  ← n-th order MarkovChain
pages/0_Home.py … 8_About_Project.py
tests/test_markov_chain.py
utils/
  state.py              ← shared corpus + cached models
  style.py              ← CSS, Plotly theme, page helpers
  live_graph.py         ← animated canvas graph
  graph_utils.py        ← static Plotly graph
  pos_tagger.py
.streamlit/config.toml  ← dark theme
```

## ☁️ Deploy

Push to GitHub, then go to **share.streamlit.io** → New App → select the repo → `app.py` → Deploy.
