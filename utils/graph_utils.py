"""
graph_utils.py  —  Plotly interactive word-transition graph
Edges rendered as Plotly annotation arrows with probability labels.
No separate scatter marker arrows — uses native arrowhead annotations.
"""
import plotly.graph_objects as go
import networkx as nx
import math
from collections import Counter


def build_graph(transitions, top_n=None, show_all=False):
    """
    Build a NetworkX DiGraph from the Markov transitions dict.

    Why we limit nodes (viva answer):
    A corpus with V unique words yields up to V*(V-1) directed edges.
    At scale this creates total overlap, unreadable labels, and O(n²)
    spring-layout slowdown. Top-N by frequency shows dominant transitions
    cleanly. The underlying model always uses the full vocabulary.
    """
    word_freq = Counter()
    for w, nexts in transitions.items():
        word_freq[w] += len(nexts)
        for n in nexts:
            word_freq[n] += 1

    keep = set(transitions.keys()) if (show_all or top_n is None) \
        else {w for w, _ in word_freq.most_common(top_n)}

    G = nx.DiGraph()
    edge_weights = Counter()

    for word, nexts in transitions.items():
        if word not in keep:
            continue
        cnt = Counter(nexts)
        for nxt, c in cnt.items():
            if nxt in keep:
                edge_weights[(word, nxt)] = c
                G.add_edge(word, nxt, weight=c)

    return G, edge_weights


def draw_interactive_graph(transitions, top_n=20, show_all=False,
                           colorscale_name="teal"):
    """
    Return a Plotly Figure with:
    - Directed annotation arrows (cyan, thickness ∝ count, no scatter markers)
    - Amber probability labels along each edge
    - Nodes coloured by out-degree (in/out gradient)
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

    # ── Layout ────────────────────────────────────────────────────────────────
    n_nodes = len(G.nodes)
    if n_nodes <= 6:
        pos = nx.circular_layout(G)
    elif n_nodes <= 20:
        pos = nx.spring_layout(G, k=2.4, iterations=120, seed=42)
    else:
        pos = nx.spring_layout(G, k=1.8, iterations=60, seed=42)

    max_w = max(edge_weights.values()) if edge_weights else 1

    # Out-degree totals per source → for normalising to probability
    out_totals = {}
    for (u, _), c in edge_weights.items():
        out_totals[u] = out_totals.get(u, 0) + c

    # ── Colour palette ────────────────────────────────────────────────────────
    cs = {
        "teal":   ["#1a2235", "#005f73", "#00B4D8", "#00F5D4"],
        "purple": ["#1a2235", "#3d2b6b", "#7B61FF", "#A78BFA"],
        "fire":   ["#1a2235", "#7f1d1d", "#ef4444", "#ff8a65"],
    }.get(colorscale_name, ["#1a2235", "#005f73", "#00B4D8", "#00F5D4"])

    # ── Build arrow annotations + probability labels ───────────────────────────
    annotations = []
    prob_x, prob_y, prob_text = [], [], []

    for (u, v), count in edge_weights.items():
        if u not in pos or v not in pos or u == v:
            continue

        x0, y0 = pos[u]
        x1, y1 = pos[v]

        prob = count / out_totals.get(u, max(count, 1))

        # Arrow weight → visual thickness and opacity
        alpha = 0.28 + 0.68 * (count / max_w)
        width = 1.5 + 5.0 * (count / max_w)
        arrow_color = f"rgba(0,245,212,{alpha:.2f})"

        # ── Arrow as Plotly annotation (data-coordinate ax/ay) ─────────────
        # x,y = arrowhead destination | ax,ay = arrow tail (source)
        # standoff pushes arrowhead back from node centre (pixels)
        annotations.append(dict(
            x=x1, y=y1,
            ax=x0, ay=y0,
            xref="x", yref="y",
            axref="x", ayref="y",
            showarrow=True,
            arrowhead=2,          # filled triangle
            arrowsize=1.4,
            arrowwidth=width,
            arrowcolor=arrow_color,
            text="",
            standoff=15,          # px gap at destination node
            startstandoff=10,     # px gap at source node
        ))

        # ── Probability label at ~42% along the edge, slight perp offset ───
        dx, dy = x1 - x0, y1 - y0
        dist = math.hypot(dx, dy)
        if dist > 0:
            px_off = (-dy / dist) * 0.045
            py_off = (dx  / dist) * 0.045
        else:
            px_off = py_off = 0.0

        lx = x0 + 0.42 * dx + px_off
        ly = y0 + 0.42 * dy + py_off

        # Only label edges with meaningful probability (avoids clutter)
        if prob >= 0.02:
            prob_x.append(lx)
            prob_y.append(ly)
            prob_text.append(f"{prob:.2f}")

    # ── Probability label trace ───────────────────────────────────────────────
    prob_trace = go.Scatter(
        x=prob_x,
        y=prob_y,
        mode="text",
        text=prob_text,
        textfont=dict(size=9, color="#FBBF24",
                      family="Space Mono, monospace"),
        hoverinfo="skip",
        showlegend=False,
    )

    # ── Node trace ─────────────────────────────────────────────────────────────
    node_x, node_y = [], []
    node_text, node_hover = [], []
    node_size, node_color_vals = [], []

    out_deg = dict(G.out_degree())
    in_deg  = dict(G.in_degree())
    max_out = max(out_deg.values()) if out_deg else 1

    for node in G.nodes():
        x, y = pos[node]
        node_x.append(x)
        node_y.append(y)
        node_text.append(node)
        od = out_deg.get(node, 0)
        id_ = in_deg.get(node, 0)
        node_size.append(26 + 24 * (od / max_out))
        node_color_vals.append(od / max_out)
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
        textfont=dict(size=11, color="#E2E8F0",
                      family="Space Mono, monospace"),
        marker=dict(
            size=node_size,
            color=node_color_vals,
            colorscale=[
                [0.00, cs[0]],
                [0.33, cs[1]],
                [0.66, cs[2]],
                [1.00, cs[3]],
            ],
            showscale=True,
            colorbar=dict(
                tickfont=dict(color="#94A3B8", size=9),
                title=dict(text="Out-degree",
                           font=dict(color="#00F5D4", size=10)),
                thickness=12,
            ),
            line=dict(color="#0A0E1A", width=2),
        ),
        hovertemplate="%{hovertext}<extra></extra>",
        hovertext=node_hover,
    )

    # ── Figure ─────────────────────────────────────────────────────────────────
    fig = go.Figure(data=[prob_trace, node_trace])
    fig.update_layout(
        annotations=annotations,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(10,14,26,0.65)",
        showlegend=False,
        hovermode="closest",
        xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
        yaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
        margin=dict(l=20, r=20, t=20, b=20),
        height=540,
        font=dict(family="Space Mono, monospace", color="#E2E8F0"),
    )
    return fig
