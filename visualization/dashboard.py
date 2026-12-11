
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st


# ======================================================================
# PAGE CONFIGURATION
# ======================================================================

st.set_page_config(
    page_title="RESQ-AI | Performance Dashboard",
    layout="wide",
    initial_sidebar_state="expanded",
)


# Newer Streamlit versions replaced use_container_width with width="stretch".
_ver = tuple(int(v) for v in st.__version__.split(".")[:2] if v.isdigit())
STRETCH = {"width": "stretch"} if _ver >= (1, 50) else {"use_container_width": True}


# ======================================================================
# THEME (one place to change every color)
# ======================================================================

THEME = {
    "bg": "#f4f6fa",
    "surface": "#ffffff",
    "surface_2": "#eef1f7",
    "border": "#dce2ec",
    "text": "#344054",
    "muted": "#667085",
    "heading": "#172033",
    "accent": "#7c5ce7",
    "good": "#059669",
}

# Same color = same algorithm in EVERY chart, so nobody has to re-read the legend.
ALGO_COLORS = {"UCS": "#e69a25", "A*": "#2585c7"}
ALGO_ORDER = ["UCS", "A*"]

# What each metric means, in plain language (shown under every chart).
METRICS = {
    "success_rate": {
        "title": "Success Rate",
        "axis": "Success rate (%)",
        "better": "higher",
        "fmt": ".0f",
        "suffix": "%",
        "help": "Percentage of people the algorithm was able to find a path to.",
    },
    "execution_time_ms": {
        "title": "Execution Time",
        "axis": "Time (ms)",
        "better": "lower",
        "fmt": ".2f",
        "suffix": " ms",
        "help": "How long the algorithm needed to compute the paths.",
    },
    "nodes_explored": {
        "title": "Nodes Explored",
        "axis": "Map cells examined",
        "better": "lower",
        "fmt": ",.0f",
        "suffix": "",
        "help": "How many map cells the search examined. Fewer means a more efficient search.",
    },
    "avg_path_cost": {
        "title": "Average Path Cost",
        "axis": "Path cost",
        "better": "lower",
        "fmt": ".2f",
        "suffix": "",
        "help": "Movement cost of the route found. Equal cost means both routes are equally good.",
    },
    "avg_path_length": {
        "title": "Average Path Length",
        "axis": "Steps",
        "better": "lower",
        "fmt": ".2f",
        "suffix": "",
        "help": "Number of movement steps in the route found.",
    },
}


# ======================================================================
# STYLE
# ======================================================================

st.markdown(f"""
<style>
    .stApp {{ background-color: {THEME['bg']}; color: {THEME['text']}; }}
    #MainMenu, footer {{ visibility: hidden; }}
    .block-container {{ padding-top: 2rem; padding-bottom: 3rem; max-width: 1400px; }}

    [data-testid="stSidebar"] {{
        background-color: {THEME['surface']};
        border-right: 1px solid {THEME['border']};
    }}

    h1, h2, h3, h4 {{ color: {THEME['heading']} !important; }}

    .main-title {{ font-size: 34px; font-weight: 800; color: {THEME['heading']}; margin-bottom: 2px; }}
    .subtitle {{ color: {THEME['muted']}; font-size: 14px; margin-bottom: 18px; }}
    .section-title {{
        font-size: 20px; font-weight: 700; color: {THEME['heading']};
        margin: 22px 0 12px 0; padding-left: 10px;
        border-left: 4px solid {THEME['accent']};
    }}

    .info-box {{
        background-color: {THEME['surface']}; border: 1px solid {THEME['border']};
        border-left: 4px solid {THEME['accent']}; padding: 12px 16px;
        border-radius: 8px; color: #475467; margin-bottom: 14px; font-size: 14px;
    }}

    div[data-testid="stMetric"] {{
        background: linear-gradient(160deg, #ffffff, #f1f3f9);
        border: 1px solid {THEME['border']}; border-top: 3px solid {THEME['accent']};
        padding: 16px 18px; border-radius: 12px;
    }}
    div[data-testid="stMetricLabel"] p {{ color: {THEME['muted']}; font-size: 13px; }}
    div[data-testid="stMetricValue"] {{ color: {THEME['heading']}; font-weight: 700; }}

    .chart-head {{ display: flex; align-items: center; gap: 10px; margin-top: 6px; }}
    .chart-title {{ font-size: 17px; font-weight: 700; color: {THEME['heading']}; }}
    .badge {{
        font-size: 11px; font-weight: 600; padding: 3px 9px; border-radius: 999px;
        border: 1px solid {THEME['border']}; color: {THEME['muted']}; background: {THEME['surface']};
    }}
    .badge.good {{ color: {THEME['good']}; border-color: {THEME['good']}55; }}
    .chart-help {{ color: {THEME['muted']}; font-size: 13px; margin: 2px 0 4px 0; }}

    .insight {{
        background: {THEME['surface']}; border: 1px solid {THEME['border']};
        border-radius: 12px; padding: 16px 18px; height: 100%;
    }}
    .insight .value {{ font-size: 30px; font-weight: 800; color: {THEME['good']}; }}
    .insight .label {{ font-size: 14px; font-weight: 600; color: {THEME['heading']}; margin-top: 2px; }}
    .insight .desc {{ font-size: 12.5px; color: {THEME['muted']}; margin-top: 4px; }}

    button[data-baseweb="tab"] {{ font-size: 15px; font-weight: 600; }}

    [data-testid="stSidebar"] [data-testid="stVerticalBlockBorderWrapper"] {{
        background: {THEME['bg']}; border-color: {THEME['border']}; border-radius: 10px;
    }}
    [data-testid="stSidebar"] label p {{ font-size: 14px; color: {THEME['text']}; }}
    [data-testid="stSidebar"] .stButton button {{
        background: {THEME['surface_2']}; border: 1px solid {THEME['border']};
        color: {THEME['text']}; border-radius: 8px;
    }}
    [data-testid="stSidebar"] .stButton button:hover {{
        border-color: {THEME['accent']}; color: {THEME['heading']};
    }}

    .side-brand {{ font-size: 22px; font-weight: 800; color: {THEME['heading']}; }}
    .side-label {{
        font-size: 11px; font-weight: 700; letter-spacing: .08em;
        color: {THEME['muted']}; text-transform: uppercase; margin: 6px 0 4px 0;
    }}
</style>
""", unsafe_allow_html=True)


# ======================================================================
# LOAD DATA
# ======================================================================

BASE_DIR = Path(__file__).resolve().parent.parent
CSV_PATH = BASE_DIR / "evaluation" / "results" / "evaluation_results.csv"

NUMERIC_COLUMNS = [
    "total_people", "reachable_people", "success_rate", "avg_path_cost",
    "avg_path_length", "nodes_explored", "execution_time_ms",
]
REQUIRED_COLUMNS = {"scenario", "algorithm", *NUMERIC_COLUMNS}


@st.cache_data
def load_data(file_path):
    data = pd.read_csv(file_path)

    for column in NUMERIC_COLUMNS:
        if column in data.columns:
            data[column] = pd.to_numeric(data[column], errors="coerce")

    # Friendly names: ASTAR -> A*
    data["algorithm"] = (
        data["algorithm"].astype(str).str.upper().replace({"ASTAR": "A*", "A_STAR": "A*"})
    )
    return data


if not CSV_PATH.exists():
    st.error("Evaluation results file was not found.")
    st.info("Run: python -m evaluation.visualize_evaluation")
    st.stop()

try:
    df = load_data(CSV_PATH)
except Exception as error:
    st.error(f"Could not load evaluation data: {error}")
    st.stop()

if not REQUIRED_COLUMNS.issubset(df.columns):
    st.error("The CSV file does not contain all required columns.")
    st.stop()

scenarios = df["scenario"].dropna().unique().tolist()


# ======================================================================
# SIDEBAR (filters)
# ======================================================================

SC_KEYS = {name: f"sc_{i}" for i, name in enumerate(scenarios)}

for _key in SC_KEYS.values():
    if _key not in st.session_state:
        st.session_state[_key] = True


def set_all_scenarios(value):
    for key in SC_KEYS.values():
        st.session_state[key] = value


def reset_filters():
    set_all_scenarios(True)
    st.session_state["sel_algorithm"] = "Both"


with st.sidebar:
    st.markdown('<div class="side-brand">RESQ-AI</div>', unsafe_allow_html=True)
    st.caption("Hospital Emergency Response System")
    st.divider()

    st.markdown('<div class="side-label">Algorithm</div>', unsafe_allow_html=True)
    selected_algorithm = st.radio(
        "Algorithm",
        ["Both", "UCS", "A*"],
        key="sel_algorithm",
        horizontal=True,
        label_visibility="collapsed",
    )

    st.markdown('<div class="side-label">Scenarios</div>', unsafe_allow_html=True)
    b1, b2 = st.columns(2)
    b1.button("Select all", on_click=set_all_scenarios, args=(True,), **STRETCH)
    b2.button("Clear", on_click=set_all_scenarios, args=(False,), **STRETCH)

    selected_scenarios = []
    with st.container(border=True):
        for name, key in SC_KEYS.items():
            if st.checkbox(name, key=key):
                selected_scenarios.append(name)

    st.caption(f"{len(selected_scenarios)} of {len(scenarios)} selected")

    st.divider()
    col_a, col_b = st.columns(2)
    col_a.button("Reset", on_click=reset_filters, **STRETCH)
    if col_b.button("Refresh", **STRETCH):
        st.cache_data.clear()
        st.rerun()

    st.divider()
    st.markdown('<div class="side-label">Project</div>', unsafe_allow_html=True)
    st.caption("Pathfinding performance: UCS vs A*")
    st.caption(f"{len(scenarios)} scenarios in the evaluation set")


# ======================================================================
# FILTER DATA
# ======================================================================

if not selected_scenarios:
    st.warning("Select at least one scenario from the sidebar.")
    st.stop()

scenario_df = df[df["scenario"].isin(selected_scenarios)].copy()
filtered = scenario_df.copy()
if selected_algorithm != "Both":
    filtered = filtered[filtered["algorithm"] == selected_algorithm]

if filtered.empty:
    st.warning("No results match the selected filters.")
    st.stop()

scenario_order = [s for s in scenarios if s in selected_scenarios]


# ======================================================================
# HEADER
# ======================================================================

st.markdown('<div class="main-title">RESQ-AI Dashboard</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="subtitle">Hospital Emergency Response System · Pathfinding Performance Analysis</div>',
    unsafe_allow_html=True,
)
st.markdown(
    '<div class="info-box">Compare how <b style="color:#e69a25">UCS</b> and '
    '<b style="color:#2585c7">A*</b> find routes to people in different emergency scenarios. '
    'Each chart shows whether a higher or lower value is better.</div>',
    unsafe_allow_html=True,
)


# ======================================================================
# KEY PERFORMANCE INDICATORS
# ======================================================================

st.markdown('<div class="section-title">Key Performance Indicators</div>', unsafe_allow_html=True)

# People counts are identical for both algorithms, so count them once.
if selected_algorithm == "Both":
    kpi_data = scenario_df[scenario_df["algorithm"] == "A*"]
    if kpi_data.empty:
        kpi_data = scenario_df[scenario_df["algorithm"] == scenario_df["algorithm"].iloc[0]]
else:
    kpi_data = filtered

total_people = int(kpi_data["total_people"].sum())
reachable_people = int(kpi_data["reachable_people"].sum())
overall_success = reachable_people / total_people * 100 if total_people else 0
avg_execution = filtered["execution_time_ms"].mean()
total_nodes = int(filtered["nodes_explored"].sum())

c1, c2, c3, c4 = st.columns(4)
c1.metric("Scenarios Tested", len(selected_scenarios))
c2.metric("People Reachable", f"{reachable_people} / {total_people}")
c3.metric("Overall Success Rate", f"{overall_success:.1f}%")
c4.metric("Avg. Execution Time", f"{avg_execution:.2f} ms")

st.caption(f"Total nodes explored across the selected results: {total_nodes:,}")


# ======================================================================
# CHART HELPER
# ======================================================================

def comparison_chart(data, metric, key):
    cfg = METRICS[metric]

    agg = data.groupby(["scenario", "algorithm"], as_index=False)[metric].mean()
    algos = [a for a in ALGO_ORDER if a in agg["algorithm"].unique()]

    better_text = "Higher is better ↑" if cfg["better"] == "higher" else "Lower is better ↓"
    st.markdown(
        f'<div class="chart-head"><span class="chart-title">{cfg["title"]}</span>'
        f'<span class="badge good">{better_text}</span></div>'
        f'<div class="chart-help">{cfg["help"]}</div>',
        unsafe_allow_html=True,
    )

    fig = px.bar(
        agg,
        x="scenario",
        y=metric,
        color="algorithm",
        barmode="group",
        text=metric,
        color_discrete_map=ALGO_COLORS,
        category_orders={"scenario": scenario_order, "algorithm": algos},
    )

    fig.update_traces(
        texttemplate="%{y:" + cfg["fmt"] + "}" + cfg["suffix"],
        textposition="outside",
        cliponaxis=False,
        textfont=dict(size=12, color=THEME["text"]),
        hovertemplate="<b>%{x}</b><br>%{fullData.name}: %{y:" + cfg["fmt"] + "}"
                      + cfg["suffix"] + "<extra></extra>",
        marker_line_width=0,
    )

    fig.update_layout(
        height=360,
        bargap=0.25,
        bargroupgap=0.06,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color=THEME["text"], size=13),
        margin=dict(l=10, r=10, t=30, b=10),
        legend=dict(title_text="", orientation="h", yanchor="bottom", y=1.02,
                    xanchor="right", x=1),
        xaxis=dict(title="", showgrid=False, linecolor=THEME["border"]),
        yaxis=dict(title=cfg["axis"], gridcolor=THEME["border"], zeroline=False,
                   rangemode="tozero"),
    )

    if metric == "success_rate":
        fig.update_yaxes(range=[0, 115])

    st.plotly_chart(fig, **STRETCH, key=key, config={"displayModeBar": False})


def insight_card(value, label, desc):
    st.markdown(
        f'<div class="insight"><div class="value">{value}</div>'
        f'<div class="label">{label}</div><div class="desc">{desc}</div></div>',
        unsafe_allow_html=True,
    )


def fmt_change(reduction):
    """reduction > 0 means A* used less than UCS -> show a minus sign."""
    sign = "−" if reduction >= 0 else "+"
    return f"{sign}{abs(reduction):.0f}%"


def pct_reduction(base, new):
    if base and base > 0:
        return (base - new) / base * 100
    return None


# ======================================================================
# TABS
# ======================================================================

tab1, tab2, tab3 = st.tabs(["Overview", "Algorithm Comparison", "Detailed Results"])


# ---------------- OVERVIEW ----------------

with tab1:
    left, right = st.columns(2, gap="large")
    with left:
        comparison_chart(filtered, "success_rate", "ov_success")
    with right:
        comparison_chart(filtered, "execution_time_ms", "ov_time")

    left, right = st.columns(2, gap="large")
    with left:
        comparison_chart(filtered, "nodes_explored", "ov_nodes")
    with right:
        comparison_chart(filtered, "avg_path_cost", "ov_cost")


# ---------------- ALGORITHM COMPARISON ----------------

with tab2:
    algos_present = set(scenario_df["algorithm"].unique())

    if selected_algorithm == "Both" and {"UCS", "A*"}.issubset(algos_present):
        means = scenario_df.groupby("algorithm")[
            ["nodes_explored", "execution_time_ms", "avg_path_cost", "avg_path_length"]
        ].mean()

        st.markdown('<div class="section-title">A* compared with UCS</div>', unsafe_allow_html=True)

        i1, i2, i3 = st.columns(3, gap="large")

        nodes_red = pct_reduction(means.loc["UCS", "nodes_explored"], means.loc["A*", "nodes_explored"])
        time_red = pct_reduction(means.loc["UCS", "execution_time_ms"], means.loc["A*", "execution_time_ms"])
        cost_diff = abs(means.loc["UCS", "avg_path_cost"] - means.loc["A*", "avg_path_cost"])

        with i1:
            if nodes_red is not None:
                insight_card(fmt_change(nodes_red),
                             "Nodes explored",
                             "Change in explored nodes by A* vs UCS (average over selected scenarios).")
        with i2:
            if time_red is not None:
                insight_card(fmt_change(time_red),
                             "Execution time",
                             "Change in computation time by A* vs UCS.")
        with i3:
            if cost_diff < 1e-9:
                insight_card("Equal", "Path cost",
                             "Both algorithms found routes of the same cost (A* stays optimal).")
            else:
                insight_card(f"{cost_diff:.2f}", "Path cost difference",
                             "Average difference in route cost between the two algorithms.")

        st.caption("A negative sign (−) means A* used less than UCS, which is better for nodes and time.")

    elif selected_algorithm != "Both":
        st.info("Select **Both** in the sidebar to compare UCS and A*.")

    st.markdown('<div class="section-title">Detailed comparison</div>', unsafe_allow_html=True)

    left, right = st.columns(2, gap="large")
    with left:
        comparison_chart(filtered, "nodes_explored", "cmp_nodes")
    with right:
        comparison_chart(filtered, "execution_time_ms", "cmp_time")

    left, right = st.columns(2, gap="large")
    with left:
        comparison_chart(filtered, "avg_path_length", "cmp_length")
    with right:
        comparison_chart(filtered, "avg_path_cost", "cmp_cost")

    st.markdown('<div class="section-title">Algorithm summary</div>', unsafe_allow_html=True)

    summary = (
        filtered.groupby("algorithm")
        .agg(
            **{
                "Avg. Execution Time (ms)": ("execution_time_ms", "mean"),
                "Avg. Nodes Explored": ("nodes_explored", "mean"),
                "Avg. Success Rate (%)": ("success_rate", "mean"),
                "Avg. Path Cost": ("avg_path_cost", "mean"),
            }
        )
        .round(2)
    )
    summary.index.name = "Algorithm"
    st.dataframe(summary, **STRETCH)


# ---------------- DETAILED RESULTS ----------------

with tab3:
    st.markdown('<div class="section-title">Evaluation results</div>', unsafe_allow_html=True)

    display_columns = [
        "scenario", "algorithm", "total_people", "reachable_people", "success_rate",
        "avg_path_cost", "avg_path_length", "nodes_explored", "execution_time_ms",
    ]

    display_data = filtered[display_columns].rename(columns={
        "scenario": "Scenario",
        "algorithm": "Algorithm",
        "total_people": "Total People",
        "reachable_people": "Reachable People",
        "success_rate": "Success Rate (%)",
        "avg_path_cost": "Avg. Path Cost",
        "avg_path_length": "Avg. Path Length",
        "nodes_explored": "Nodes Explored",
        "execution_time_ms": "Execution Time (ms)",
    })

    st.dataframe(
        display_data.round(2),
        **STRETCH,
        hide_index=True,
        column_config={
            "Success Rate (%)": st.column_config.ProgressColumn(
                "Success Rate (%)", min_value=0, max_value=100, format="%.0f%%"
            ),
            "Nodes Explored": st.column_config.NumberColumn(format="%d"),
            "Execution Time (ms)": st.column_config.NumberColumn(format="%.2f"),
        },
    )

    st.download_button(
        label="Download filtered results (CSV)",
        data=display_data.to_csv(index=False).encode("utf-8-sig"),
        file_name="RESQ_AI_Evaluation_Results.csv",
        mime="text/csv",
    )



# ======================================================================
# FOOTER
# ======================================================================

st.divider()
st.caption("RESQ-AI · Hospital Emergency Response System · Evaluation Dashboard")
st.caption(
    "Note: These metrics evaluate individual pathfinding performance, "
    "not complete multi-agent rescue success."
)
