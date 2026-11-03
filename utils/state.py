"""Shared corpus + cached models so pages don't retrain on every rerun."""
import streamlit as st
from models.markov_chain import MarkovChain

DEFAULT_CORPUS = "data/default_corpus.txt"


def default_corpus():
    with open(DEFAULT_CORPUS, encoding="utf-8") as f:
        return f.read()


def corpus():
    if "training_text" not in st.session_state:
        st.session_state.training_text = default_corpus()
    return st.session_state.training_text


@st.cache_resource(max_entries=12, show_spinner=False)
def _trained(text, order):
    model = MarkovChain(order)
    model.train(text)
    return model


def get_model(order=1):
    return _trained(corpus(), order)
