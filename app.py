import streamlit as st
from utils.style import load_css

st.set_page_config(page_title="Markov NLP Playground", page_icon="🧠", layout="wide")
st.markdown(load_css(), unsafe_allow_html=True)
st.logo("assets/logo.svg", size="large")

nav = st.navigation({
    "": [st.Page("pages/0_Home.py", title="Home", icon=":material/hub:", default=True)],
    "Build the model": [
        st.Page("pages/1_Training_Data.py", title="Training Data", icon=":material/description:"),
        st.Page("pages/5_Transition_Matrix.py", title="Transition Matrix", icon=":material/grid_on:"),
    ],
    "Use the model": [
        st.Page("pages/2_Text_Generator.py", title="Text Generator", icon=":material/auto_awesome:"),
        st.Page("pages/3_Next_Word_Prediction.py", title="Next Word Prediction", icon=":material/keyboard:"),
        st.Page("pages/4_Sentence_Probability.py", title="Sentence Probability", icon=":material/functions:"),
    ],
    "Explore": [
        st.Page("pages/6_Visualizations.py", title="Visualizations", icon=":material/scatter_plot:"),
        st.Page("pages/7_POS_Tagger.py", title="POS Tagger", icon=":material/sell:"),
    ],
    "Learn": [st.Page("pages/8_About_Project.py", title="About & References", icon=":material/menu_book:")],
})
nav.run()
