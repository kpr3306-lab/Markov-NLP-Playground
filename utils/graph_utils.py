"""
graph_utils.py  –  Plotly-based interactive word-transition graph
"""
import plotly.graph_objects as go
import networkx as nx
import math
from collections import Counter


def build_graph(transitions, top_n=None, min_edge_weight=0, show_all=False):
    """
    Build a NetworkX DiGraph from the Markov transitions dict.
    
    Why do we limit nodes?
    ──────────────────────
    The default corpus has ~20 unique words → a full graph is fine.
    With a large corpus (500+ words), every word becomes a node and the
    resulting graph has thousands of edges that completely overlap each other,
    making it unreadable.  Spring-layout physics also becomes very slow.
    We therefore pick the top-N most-frequent words so the graph is clean
    and communicates the dominant transitions clearly.
    
    Args:
        transitions  : dict {word: [next_word, …]}
        top_n        : keep only the top-N frequent source words (None = all)
        min_edge_weight: minimum number of times an edge must appear
        show_all     : override top_n and show every node
    """
    # Count all words
    all_words = list(transitions.keys())
    word_freq  = Counter()
    for w, nexts in transitions.items():
        word_freq[w] += len(nexts)
        for n in nexts:
            word_freq[n] += 1

    if show_all or top_n is None:
        keep = set(all_words)
    else:
        keep = {w for w, _ in word_freq.most_common(top_n)}

    G = nx.DiGraph()
    edge_weights = Counter()

    for word, nexts in transitions.items():
        if word not in keep:
            continue
        cnt = Counter(nexts)
        for nxt, c in cnt.items():
            if nxt in keep and c > min_edge_weight:
                edge_weights[(word, nxt)] = c
                G.add_edge(word, nxt, weight=c)

    return G, edge_weights


def draw_interactive_graph(transitions, top_n=20, show_all=False, colorscale_name="teal"):
    """
    Return a Plotly Figure of the word-transition graph.
    Edges are coloured and thickened by transition count.
    Nodes are sized by out-degree (number of unique successors).
    Hovering shows exact transition counts.
    """
    G, edge_weights = build_graph(transitions, top_n=top_n, show_all=show_all)

    if len(G.nodes) == 0:
        fig = go.Figure()
        fig.add_annotation(text="No graph data — train the model first.",
                           x=0.5, y=0.5, showarrow=False,
                           font=dict(color="#6B7280", size=14))
        fig.update_layout(paper_bgcolor="rgba(0,0,0,0)",
                          plot_bgcolor="rgba(0,0,0,0)", height=400)
        return fig

    # Layout
    if len(G.nodes) <= 8:
        pos = nx.circular_layout(G)
    elif len(G.nodes) <= 20:
        pos = nx.spring_layout(G, k=2.0, iterations=80, seed=42)
    else:
        pos = nx.spring_layout(G, k=1.5, iterations=50, seed=42)

    max_w = max(edge_weights.values()) if edge_weights else 1

    # ── Edge traces (one per edge for individual hover) ───────────────────────
    edge_traces = []
    for (u, v), w in edge_weights.items():
        if u not in pos or v not in pos:
            continue
        x0, y0 = pos[u]
        x1, y1 = pos[v]

        # Offset control point slightly for self-loops
        if u == v:
            continue

        # Colour by weight
        alpha = 0.25 + 0.65 * (w / max_w)
        color = f"rgba(0,245,212,{alpha:.2f})"
        width = 1.0 + 3.5 * (w / max_w)

        edge_traces.append(go.Scatter(
            x=[x0, x1, None], y=[y0, y1, None],
            mode="lines",
            line=dict(color=color, width=width),
            hoverinfo="text",
            hovertext=f"<b>{u}</b> → <b>{v}</b><br>count: {w}",
            showlegend=False,
        ))

    # ── Arrowhead markers ─────────────────────────────────────────────────────
    arrow_traces = []
    for (u, v), w in edge_weights.items():
        if u not in pos or v not in pos or u == v:
            continue
        x0, y0 = pos[u]
        x1, y1 = pos[v]
        # Place arrow near the destination node
        dx, dy = x1 - x0, y1 - y0
        dist = math.hypot(dx, dy)
        if dist == 0:
            continue
        # Back off slightly so arrow sits on node edge
        offset = 0.08
        ax = x1 - offset * dx / dist
        ay = y1 - offset * dy / dist
        alpha = 0.35 + 0.55 * (w / max_w)
        arrow_traces.append(go.Scatter(
            x=[ax], y=[ay], mode="markers",
            marker=dict(symbol="arrow", size=10, angle=math.degrees(math.atan2(-dy, dx)),
                        color=f"rgba(0,245,212,{alpha:.2f})",
                        line=dict(color="rgba(0,0,0,0)", width=0)),
            hoverinfo="skip", showlegend=False,
        ))

    # ── Node trace ────────────────────────────────────────────────────────────
    node_x, node_y, node_text, node_hover, node_size, node_color = [], [], [], [], [], []

    out_degrees = dict(G.out_degree())
    in_degrees  = dict(G.in_degree())
    max_out = max(out_degrees.values()) if out_degrees else 1

    # Colour scheme
    cs = {
        "teal":   ["#1a2235", "#005f73", "#00B4D8", "#00F5D4"],
        "purple": ["#1a2235", "#3d2b6b", "#7B61FF", "#A78BFA"],
        "fire":   ["#1a2235", "#7f1d1d", "#ef4444", "#ff8a65"],
    }.get(colorscale_name, ["#1a2235","#005f73","#00B4D8","#00F5D4"])

    for node in G.nodes():
        x, y = pos[node]
        node_x.append(x)
        node_y.append(y)
        node_text.append(node)
        od = out_degrees.get(node, 0)
        id_ = in_degrees.get(node, 0)
        node_size.append(22 + 20 * (od / max_out))
        # Colour by out-degree
        frac = od / max_out
        node_color.append(frac)
        node_hover.append(
            f"<b>{node}</b><br>"
            f"Out-degree (unique successors): {od}<br>"
            f"In-degree (unique predecessors): {id_}"
        )

    node_trace = go.Scatter(
        x=node_x, y=node_y,
        mode="markers+text",
        text=node_text,
        textposition="top center",
        textfont=dict(size=11, color="#E2E8F0", family="Space Mono, monospace"),
        marker=dict(
            size=node_size,
            color=node_color,
            colorscale=[[0, cs[0]], [0.33, cs[1]], [0.66, cs[2]], [1.0, cs[3]]],
            showscale=True,
            colorbar=dict(
                tickfont=dict(color="#94A3B8", size=9),
                title=dict(text="Out-degree", font=dict(color="#00F5D4", size=10)),
                thickness=12,
            ),
            line=dict(color="#0A0E1A", width=2),
        ),
        hovertemplate="%{hovertext}<extra></extra>",
        hovertext=node_hover,
    )

    fig = go.Figure(data=edge_traces + arrow_traces + [node_trace])
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(10,14,26,0.6)",
        showlegend=False,
        hovermode="closest",
        xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
        yaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
        margin=dict(l=20, r=20, t=20, b=20),
        height=520,
        font=dict(family="Space Mono, monospace", color="#E2E8F0"),
    )
    return fig
