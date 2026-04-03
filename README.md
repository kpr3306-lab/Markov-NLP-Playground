# 🧠 Markov Chain NLP Playground

**B.Tech · Data Science · Stochastic Processes & Applications**

An interactive Streamlit app demonstrating Markov Chain applications in NLP.

## 🚀 Run Locally

```bash
# 1. Clone / unzip the project
cd markov-nlp-playground

# 2. Install dependencies
pip install -r requirements.txt

# 3. (Optional but recommended) Download NLTK data for best POS accuracy
python -c "import nltk; nltk.download('averaged_perceptron_tagger'); nltk.download('punkt')"

# 4. Run
streamlit run app.py
```

Open **http://localhost:8501** in your browser.

## 📦 Pages

| Page | Description |
|------|-------------|
| 🏠 Home | Module cards — click any to navigate |
| 📂 Training Dataset | Edit corpus, view word/bigram stats |
| ✍️ Text Generator | Markov chain text generation with seed pills |
| 🔮 Next Word Prediction | P(w′\|w) bar chart, pie chart, full table |
| 📊 Sentence Probability | Per-bigram breakdown + sentence ranking |
| 📈 Transition Matrix | Interactive heatmap + row-sum validation |
| 🌐 Visualizations | Word graph, state simulator, stationary distribution |
| 🏷️ POS Tagger | NLTK / rule-based part-of-speech tagging |
| 📘 About & References | Theory, tech stack, 10 academic references |

## 📂 Structure

```
markov-nlp-playground/
├── app.py
├── requirements.txt
├── data/
│   ├── default_corpus.txt          ← Small default corpus
│   └── nlp_training_corpus.txt     ← Large NLP corpus (1460 words)
├── models/
│   └── markov_chain.py             ← MarkovChain class
├── pages/
│   ├── 1_Training_Data.py
│   ├── 2_Text_Generator.py
│   ├── 3_Next_Word_Prediction.py
│   ├── 4_Sentence_Probability.py
│   ├── 5_Transition_Matrix.py
│   ├── 6_Visualizations.py
│   ├── 7_About_Project.py
│   └── 8_POS_Tagger.py
├── utils/
│   ├── style.py
│   ├── graph_utils.py
│   └── pos_tagger.py
└── .streamlit/
    └── config.toml
```

## ☁️ Deploy on Streamlit Cloud

```bash
git init && git add . && git commit -m "Initial commit"
git remote add origin https://github.com/YOUR_USERNAME/markov-nlp-playground.git
git push -u origin main
```
Then go to **share.streamlit.io** → New App → select repo → `app.py` → Deploy.
