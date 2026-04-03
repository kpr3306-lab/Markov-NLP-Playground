import streamlit as st
from models.markov_chain import MarkovChain
from utils.style import load_css
from utils.graph_utils import draw_interactive_graph
import plotly.graph_objects as go
import numpy as np

st.set_page_config(page_title="Visualizations · Markov NLP", page_icon="🌐", layout="wide")
st.markdown(load_css(), unsafe_allow_html=True)

if "training_text" not in st.session_state:
    with open("data/default_corpus.txt") as f:
        st.session_state.training_text = f.read()

st.markdown("""
<div class="hero-box">
  <p class="page-title">🌐 Markov Chain Visualizations</p>
  <p class="page-subtitle">
    Interactive word-transition graph, Markov state simulator, and
    stationary distribution convergence analysis.
  </p>
</div>
""", unsafe_allow_html=True)

text = st.session_state.training_text
model = MarkovChain()
model.train(text)
unique_words = len(set(text.lower().split()))

tab1, tab2, tab3 = st.tabs(
    ["  🌐 Word Graph  ", "  🎲 State Simulator  ", "  📈 Stationary Distribution  "])

# ── TAB 1: Word Graph ──────────────────────────────────────────────────────────
with tab1:
    col_ctrl, col_why = st.columns([1, 2], gap="medium")

    with col_ctrl:
        st.markdown('<span class="section-label">GRAPH OPTIONS</span>', unsafe_allow_html=True)

        show_all = st.checkbox(
            f"Show ALL {unique_words} nodes",
            value=False,
            help="Warning: graphs with many nodes become unreadable."
        )
        if not show_all:
            top_n = st.slider("Max nodes to display", 5, min(40, unique_words), min(20, unique_words))
        else:
            top_n = unique_words

        colorscale = st.selectbox("Node colour theme", ["teal", "purple", "fire"])

    with col_why:
        st.markdown('<span class="section-label">WHY WE LIMIT NODES (viva answer)</span>',
                    unsafe_allow_html=True)
        st.markdown(f"""
        <div style="background:#111827;border:1px solid rgba(251,191,36,.2);
                    border-radius:12px;padding:1rem 1.3rem;font-size:.79rem;
                    color:#9CA3AF;line-height:1.85;">
          <b style="color:#FBBF24;">Q: Why not show every word as a node?</b><br><br>
          Your corpus has <b style="color:#00F5D4;">{unique_words}</b> unique words.
          A complete directed graph over all of them would have up to
          <b style="color:#00F5D4;">{unique_words*(unique_words-1):,}</b> possible edges.<br><br>
          At that scale:<br>
          • Edges completely overlap — graph is unreadable<br>
          • Spring-layout physics becomes very slow (O(n²) per iteration)<br>
          • Node labels collide and can't be distinguished<br><br>
          We therefore display only the <b style="color:#00F5D4;">top-N most-frequent words</b>
          — this reveals the dominant transitions cleanly while remaining
          interpretable. The selection is purely for <em>visualisation quality</em>;
          the underlying Markov model always uses the full vocabulary.
        </div>
        """, unsafe_allow_html=True)

    if show_all and unique_words > 50:
        st.warning(f"⚠️ Showing all {unique_words} nodes. The graph may be dense and slow "
                   f"to render. Consider using top-N for a cleaner view.")

    with st.spinner("Rendering graph…"):
        fig = draw_interactive_graph(model.transitions, top_n=top_n,
                                     show_all=show_all, colorscale_name=colorscale)
    st.plotly_chart(fig, use_container_width=True)
    st.caption("Hover over nodes to see degree info. Edge thickness = transition frequency. "
               "Teal nodes have more outgoing transitions.")

# ── TAB 2: State Simulator ─────────────────────────────────────────────────────
with tab2:
    st.markdown('<span class="section-label">MARKOV CHAIN STATE SIMULATOR</span>',
                unsafe_allow_html=True)
    st.markdown("""
    <p style="font-size:.8rem;color:#6B7280;margin-bottom:1rem;">
    Simulate a random walk through the learned word-transition graph.
    Watch how frequently each word is visited over many steps.
    </p>""", unsafe_allow_html=True)

    all_words_list = sorted(model.transitions.keys())
    if not all_words_list:
        st.error("Train the model first (go to Training Dataset page).")
        st.stop()

    col_s1, col_s2 = st.columns([1, 2], gap="medium")
    with col_s1:
        start_state = st.selectbox("Start word", all_words_list)
        n_steps = st.slider("Steps", 10, 500, 100, 10)
        sim_seed = st.number_input("Random seed", value=42, min_value=0, max_value=9999)
        run_sim = st.button("▶ Run Simulation", use_container_width=True)

    if run_sim or True:
        import random
        random.seed(int(sim_seed))
        path = [start_state]
        current = start_state
        for _ in range(n_steps - 1):
            nexts = model.transitions.get(current)
            if not nexts:
                current = random.choice(all_words_list)
            else:
                current = random.choice(nexts)
            path.append(current)

        with col_s2:
            # State trajectory scatter
            fig_traj = go.Figure(go.Scatter(
                x=list(range(len(path))),
                y=path,
                mode="lines+markers",
                line=dict(color="#00F5D4", width=1.2),
                marker=dict(size=5,
                            color=list(range(len(path))),
                            colorscale=[[0,"#FF6B6B"],[0.5,"#7B61FF"],[1,"#00F5D4"]],
                            showscale=False),
                hovertemplate="Step %{x}<br>Word: <b>%{y}</b><extra></extra>",
            ))
            fig_traj.update_layout(
                paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                font=dict(family="Space Mono, monospace", color="#E2E8F0", size=10),
                xaxis=dict(title="Step", gridcolor="rgba(255,255,255,.04)"),
                yaxis=dict(title="Word (state)", gridcolor="rgba(255,255,255,.03)",
                           categoryorder="array", categoryarray=sorted(set(path))),
                margin=dict(l=10, r=10, t=20, b=30), height=300,
                title=dict(text="State Trajectory", font=dict(color="#00F5D4", size=12)),
            )
            st.plotly_chart(fig_traj, use_container_width=True)

        # Empirical visit frequency
        from collections import Counter as Cnt
        visit_freq = Cnt(path)
        top_visited = visit_freq.most_common(12)

        fig_freq = go.Figure(go.Bar(
            x=[c for _, c in top_visited],
            y=[w for w, _ in top_visited],
            orientation="h",
            marker=dict(
                color=[c/n_steps for _, c in top_visited],
                colorscale=[[0,"#1a2235"],[0.4,"#7B61FF"],[1.0,"#00F5D4"]],
                showscale=False,
            ),
            text=[f"{c/n_steps:.3f}" for _, c in top_visited],
            textposition="outside",
            textfont=dict(color="#94A3B8", size=9),
            hovertemplate="<b>%{y}</b><br>Visits: %{x} (freq: %{text})<extra></extra>",
        ))
        fig_freq.update_layout(
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
            font=dict(family="Space Mono, monospace", color="#E2E8F0", size=10),
            title=dict(text=f"Word Visit Frequency ({n_steps} steps)",
                       font=dict(color="#00F5D4", size=12)),
            xaxis=dict(title="Visit Count", gridcolor="rgba(255,255,255,.04)"),
            yaxis=dict(gridcolor="rgba(0,0,0,0)", tickfont=dict(size=9)),
            margin=dict(l=10, r=70, t=45, b=10), height=320,
        )
        st.plotly_chart(fig_freq, use_container_width=True)

# ── TAB 3: Stationary Distribution ────────────────────────────────────────────
with tab3:
    st.markdown('<span class="section-label">STATIONARY DISTRIBUTION π</span>',
                unsafe_allow_html=True)
    st.markdown("""
    <p style="font-size:.8rem;color:#6B7280;margin-bottom:1rem;">
    For an ergodic Markov chain, π satisfies <b>π · P = π</b>.
    It describes the long-run fraction of time spent in each state,
    regardless of the starting state.
    </p>""", unsafe_allow_html=True)

    # Build sub-matrix for top words
    from collections import Counter as Cnt2
    wf = Cnt2(text.lower().split())
    top_k = min(15, len(model.transition_probs))
    top_w = [w for w, _ in wf.most_common(top_k) if w in model.transition_probs]
    n = len(top_w)

    if n < 2:
        st.info("Need at least 2 words with transitions for this analysis.")
    else:
        idx_map = {w: i for i, w in enumerate(top_w)}
        P = np.zeros((n, n))
        for i, wi in enumerate(top_w):
            for wj, p in model.transition_probs.get(wi, {}).items():
                if wj in idx_map:
                    P[i][idx_map[wj]] = p
            row_sum = P[i].sum()
            if row_sum > 0:
                P[i] /= row_sum   # re-normalise for the sub-matrix
            else:
                P[i][i] = 1.0    # absorbing if no transition to tracked words

        # Compute stationary via left eigenvectors
        try:
            eigenvalues, eigenvectors = np.linalg.eig(P.T)
            idx_ev = np.argmin(np.abs(eigenvalues - 1.0))
            pi = np.real(eigenvectors[:, idx_ev])
            pi = np.abs(pi)
            pi = pi / pi.sum()
        except Exception:
            pi = np.ones(n) / n   # uniform fallback

        col_pi, col_conv = st.columns([1, 1], gap="medium")

        with col_pi:
            st.markdown('<span class="section-label">THEORETICAL π VALUES</span>',
                        unsafe_allow_html=True)
            fig_pi = go.Figure(go.Bar(
                x=top_w, y=pi.tolist(),
                marker=dict(
                    color=pi.tolist(),
                    colorscale=[[0,"#1a2235"],[0.4,"#7B61FF"],[1.0,"#00F5D4"]],
                    showscale=False,
                    line=dict(color="rgba(0,0,0,0)"),
                ),
                text=[f"{v:.3f}" for v in pi],
                textposition="outside",
                textfont=dict(color="#94A3B8", size=9),
                hovertemplate="<b>%{x}</b><br>π = %{y:.4f}<extra></extra>",
            ))
            fig_pi.update_layout(
                paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                font=dict(family="Space Mono, monospace", color="#E2E8F0", size=10),
                title=dict(text="Stationary Distribution π",
                           font=dict(color="#00F5D4", size=12)),
                xaxis=dict(tickangle=-35, gridcolor="rgba(0,0,0,0)"),
                yaxis=dict(title="π(state)", gridcolor="rgba(255,255,255,.04)"),
                margin=dict(l=10, r=10, t=45, b=60), height=300,
            )
            st.plotly_chart(fig_pi, use_container_width=True)

        with col_conv:
            st.markdown('<span class="section-label">CONVERGENCE TABLE (from word 0)</span>',
                        unsafe_allow_html=True)
            steps_list = [0, 1, 2, 5, 10, 20, 50]
            conv_rows = []
            init = np.zeros(n); init[0] = 1.0
            current_dist = init.copy()
            mat_pow = np.eye(n)
            for s in steps_list:
                if s == 0:
                    row_dist = init.copy()
                else:
                    for _ in range(s - (steps_list[steps_list.index(s)-1] if steps_list.index(s) > 0 else 0)):
                        mat_pow = mat_pow @ P
                    row_dist = init @ mat_pow
                conv_rows.append({"t": s, **{top_w[i]: round(row_dist[i], 4) for i in range(min(5, n))}})

            import pandas as pd
            df_conv = pd.DataFrame(conv_rows).set_index("t")
            # Add π row
            pi_row = pd.DataFrame([{"t": "π(∞)", **{top_w[i]: round(pi[i], 4) for i in range(min(5, n))}}]).set_index("t")
            df_conv = pd.concat([df_conv, pi_row])
            st.dataframe(df_conv, use_container_width=True, height=300)

        st.markdown("""
        <div style="background:#111827;border:1px solid rgba(0,245,212,.1);
                    border-radius:10px;padding:.85rem 1.1rem;font-size:.78rem;color:#6B7280;
                    margin-top:.75rem;line-height:1.8;">
          <b style="color:#00F5D4;">Key result:</b> For an ergodic Markov chain,
          the distribution over states converges to the unique stationary distribution π
          regardless of the starting state — this is the <em>ergodic theorem</em>.
          The word with the highest π value is the one the chain visits most often
          in the long run.
        </div>""", unsafe_allow_html=True)

st.markdown("""<div class="footer">🌐 Visualizations &nbsp;·&nbsp; Markov NLP Playground<br>
<span>Word graph · State simulator · Stationary distribution</span></div>""",
unsafe_allow_html=True)
