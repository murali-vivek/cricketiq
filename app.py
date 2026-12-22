
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="CricketIQ | Cricket Analytics",
    page_icon="🏏",
    layout="wide",
    initial_sidebar_state="expanded",
)

DATA_DIR = Path(__file__).parent / "data"


# --------------------------------------------------
# DATA LOADING
# --------------------------------------------------

@st.cache_data
def load_data(filename):
    path = DATA_DIR / filename

    if not path.exists():
        raise FileNotFoundError(f"Missing data file: {path}")

    return pd.read_csv(path)


try:
    batting = load_data("batting_leaderboard.csv")
    bowling = load_data("bowling_leaderboard.csv")
    matches = load_data("match_totals.csv")
    bowler_matches = load_data("bowler_match_stats.csv")
    venues = load_data("venue_stats.csv")

except Exception as error:
    st.error(f"Unable to load dashboard data: {error}")
    st.info(
        "Check that all five CSV files are inside the repository's data/ folder."
    )
    st.stop()


# --------------------------------------------------
# DATA PREPARATION
# --------------------------------------------------

matches["match_date"] = pd.to_datetime(
    matches["match_date"], errors="coerce"
)

bowler_matches["match_date"] = pd.to_datetime(
    bowler_matches["match_date"], errors="coerce"
)

for column in ["runs", "fours", "sixes", "balls_faced"]:
    batting[column] = pd.to_numeric(
        batting[column], errors="coerce"
    ).fillna(0)

for column in ["wickets", "runs_conceded", "legal_balls"]:
    bowling[column] = pd.to_numeric(
        bowling[column], errors="coerce"
    ).fillna(0)

matches["match_total_runs"] = pd.to_numeric(
    matches["match_total_runs"], errors="coerce"
)

bowler_matches["wickets"] = pd.to_numeric(
    bowler_matches["wickets"], errors="coerce"
)

bowler_matches["runs_conceded"] = pd.to_numeric(
    bowler_matches["runs_conceded"], errors="coerce"
)


# --------------------------------------------------
# CUSTOM STYLING
# --------------------------------------------------

st.markdown(
    """
    <style>
    .stApp {
        background-color: #0b1220;
    }

    [data-testid="stSidebar"] {
        background-color: #111c2e;
    }

    .hero {
        padding: 24px 28px;
        border-radius: 16px;
        background: linear-gradient(120deg, #123c32, #14243c);
        border: 1px solid #285344;
        margin-bottom: 24px;
    }

    .hero h1 {
        color: #ffffff;
        font-size: 38px;
        margin-bottom: 4px;
    }

    .hero p {
        color: #b9d4c8;
        font-size: 15px;
        margin-bottom: 0;
    }

    div[data-testid="stMetric"] {
        background: #142238;
        border: 1px solid #263c57;
        padding: 16px;
        border-radius: 12px;
    }

    div[data-testid="stMetricLabel"] {
        color: #aabbd0;
    }

    div[data-testid="stMetricValue"] {
        color: #ffffff;
    }

    h2, h3 {
        color: #edf4ff;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

st.sidebar.markdown("# 🏏 CricketIQ")
st.sidebar.caption("Cricket analytics platform")
st.sidebar.divider()

page = st.sidebar.radio(
    "Explore",
    ["Overview", "Batting", "Bowling", "Matches"],
)

st.sidebar.divider()
st.sidebar.caption("Data engineering")
st.sidebar.markdown(
    """
    - Apache Spark / PySpark
    - Azure Databricks
    - Azure Data Lake Storage
    - Delta datasets
    - Streamlit + Plotly
    """
)


# --------------------------------------------------
# HEADER
# --------------------------------------------------

st.markdown(
    """
    <div class="hero">
        <h1>🏏 CricketIQ</h1>
        <p>
            Explore player performances, match statistics
            and cricket insights through data.
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)


# --------------------------------------------------
# OVERVIEW
# --------------------------------------------------

if page == "Overview":

    top_batter = batting.sort_values(
        "runs", ascending=False
    ).iloc[0]

    top_bowler = bowling.sort_values(
        ["wickets", "economy"],
        ascending=[False, True],
    ).iloc[0]

    highest_match = matches.sort_values(
        "match_total_runs", ascending=False
    ).iloc[0]

    best_bowling = bowler_matches.sort_values(
        ["wickets", "runs_conceded"],
        ascending=[False, True],
    ).iloc[0]

    top_venue = venues.sort_values(
        "matches_hosted", ascending=False
    ).iloc[0]

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Matches analysed",
        f"{matches['match_id'].nunique():,}",
    )

    c2.metric(
        "Highest run scorer",
        str(top_batter["batter"]),
        f"{int(top_batter['runs'])} runs",
    )

    c3.metric(
        "Leading wicket taker",
        str(top_bowler["bowler"]),
        f"{int(top_bowler['wickets'])} wickets",
    )

    c4.metric(
        "Highest match total",
        f"{int(highest_match['match_total_runs'])}",
        str(highest_match["match_id"]),
    )

    st.divider()

    left, right = st.columns(2)

    with left:
        st.subheader("🏆 Top 10 run scorers")

        top_runs = batting.nlargest(10, "runs").sort_values("runs")

        fig = px.bar(
            top_runs,
            x="runs",
            y="batter",
            orientation="h",
            text="runs",
            color="runs",
            color_continuous_scale="Teal",
        )

        fig.update_layout(
            height=420,
            template="plotly_dark",
            showlegend=False,
            coloraxis_showscale=False,
            xaxis_title="Runs",
            yaxis_title="",
        )

        st.plotly_chart(fig, use_container_width=True)

    with right:
        st.subheader("🎯 Top 10 wicket takers")

        top_wickets = bowling.nlargest(10, "wickets").sort_values(
            "wickets"
        )

        fig = px.bar(
            top_wickets,
            x="wickets",
            y="bowler",
            orientation="h",
            text="wickets",
            color="wickets",
            color_continuous_scale="Viridis",
        )

        fig.update_layout(
            height=420,
            template="plotly_dark",
            showlegend=False,
            coloraxis_showscale=False,
            xaxis_title="Wickets",
            yaxis_title="",
        )

        st.plotly_chart(fig, use_container_width=True)

    st.divider()

    st.subheader("📊 Match totals")

    chart_data = matches.sort_values(
        "match_date"
    ).copy()

    chart_data["match_label"] = (
        chart_data["match_id"].astype(str)
    )

    fig = px.bar(
        chart_data,
        x="match_label",
        y="match_total_runs",
        color="match_total_runs",
        color_continuous_scale="Teal",
        hover_data=["match_date", "total_wickets"],
        labels={
            "match_label": "Match",
            "match_total_runs": "Combined runs",
        },
    )

    fig.update_layout(
        template="plotly_dark",
        height=380,
        coloraxis_showscale=False,
    )

    st.plotly_chart(fig, use_container_width=True)

    st.divider()

    a, b, c = st.columns(3)

    a.metric(
        "Best bowling figures",
        f"{int(best_bowling['wickets'])}/"
        f"{int(best_bowling['runs_conceded'])}",
        str(best_bowling["bowler"]),
    )

    b.metric(
        "Most matches hosted",
        int(top_venue["matches_hosted"]),
        str(top_venue["venue"]),
    )

    c.metric(
        "Players analysed",
        batting["batter"].nunique(),
    )


# --------------------------------------------------
# BATTING
# --------------------------------------------------

elif page == "Batting":

    st.title("🏏 Batting Analytics")
    st.caption("Explore individual batting performances.")

    search = st.text_input("Search batter")

    filtered = batting.copy()

    if search:
        filtered = filtered[
            filtered["batter"].str.contains(
                search, case=False, na=False
            )
        ]

    sort_column = st.selectbox(
        "Rank players by",
        ["runs", "strike_rate", "fours", "sixes"],
        format_func=lambda x: {
            "runs": "Total runs",
            "strike_rate": "Strike rate",
            "fours": "Fours",
            "sixes": "Sixes",
        }[x],
    )

    filtered = filtered.sort_values(
        sort_column, ascending=False
    )

    st.dataframe(
        filtered,
        use_container_width=True,
        hide_index=True,
    )

    st.subheader("Run scoring comparison")

    chart = filtered.head(15).sort_values("runs")

    fig = px.bar(
        chart,
        x="runs",
        y="batter",
        orientation="h",
        color="strike_rate",
        color_continuous_scale="Teal",
        hover_data=["fours", "sixes", "strike_rate"],
    )

    fig.update_layout(
        template="plotly_dark",
        height=500,
        xaxis_title="Runs",
        yaxis_title="",
    )

    st.plotly_chart(fig, use_container_width=True)


# --------------------------------------------------
# BOWLING
# --------------------------------------------------

elif page == "Bowling":

    st.title("🎯 Bowling Analytics")
    st.caption("Explore wickets, economy and bowling performances.")

    search = st.text_input("Search bowler")

    filtered = bowling.copy()

    if search:
        filtered = filtered[
            filtered["bowler"].str.contains(
                search, case=False, na=False
            )
        ]

    sort_column = st.selectbox(
        "Rank bowlers by",
        ["wickets", "economy", "bowling_strike_rate"],
        format_func=lambda x: {
            "wickets": "Wickets",
            "economy": "Economy rate",
            "bowling_strike_rate": "Bowling strike rate",
        }[x],
    )

    ascending = sort_column != "wickets"

    filtered = filtered.sort_values(
        sort_column,
        ascending=ascending,
        na_position="last",
    )

    st.dataframe(
        filtered,
        use_container_width=True,
        hide_index=True,
    )

    st.subheader("Wicket comparison")

    chart = filtered.nlargest(15, "wickets").sort_values(
        "wickets"
    )

    fig = px.bar(
        chart,
        x="wickets",
        y="bowler",
        orientation="h",
        color="economy",
        color_continuous_scale="Teal",
        hover_data=["runs_conceded", "overs"],
    )

    fig.update_layout(
        template="plotly_dark",
        height=500,
        xaxis_title="Wickets",
        yaxis_title="",
    )

    st.plotly_chart(fig, use_container_width=True)

    st.divider()

    st.subheader("Best individual bowling performances")

    best_performances = bowler_matches.sort_values(
        ["wickets", "runs_conceded"],
        ascending=[False, True],
    ).head(15)

    st.dataframe(
        best_performances,
        use_container_width=True,
        hide_index=True,
    )


# --------------------------------------------------
# MATCHES
# --------------------------------------------------

elif page == "Matches":

    st.title("🏟️ Match Analytics")
    st.caption("Explore match scores and venue statistics.")

    highest = matches.sort_values(
        "match_total_runs", ascending=False
    ).iloc[0]

    lowest = matches.sort_values(
        "match_total_runs", ascending=True
    ).iloc[0]

    c1, c2 = st.columns(2)

    c1.metric(
        "Highest combined total",
        int(highest["match_total_runs"]),
        str(highest["match_id"]),
    )

    c2.metric(
        "Lowest combined total",
        int(lowest["match_total_runs"]),
        str(lowest["match_id"]),
    )

    st.subheader("All match totals")

    st.dataframe(
        matches.sort_values(
            "match_total_runs", ascending=False
        ),
        use_container_width=True,
        hide_index=True,
    )

    st.divider()

    st.subheader("🏟️ Venue statistics")

    st.dataframe(
        venues.sort_values(
            "matches_hosted", ascending=False
        ),
        use_container_width=True,
        hide_index=True,
    )

    st.divider()

    st.subheader("Individual innings scores")

    # Match totals contain combined scores.
    # This section uses the innings data available in the match totals
    # only when separate innings-level data is provided.
    st.info(
        "The current match_totals dataset contains combined match "
        "scores. Individual innings scorecards can be added in a "
        "future data pipeline enhancement."
    )


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()

st.caption(
    "CricketIQ | Built with Python, PySpark, Azure Databricks, "
    "Azure Data Lake Storage, Streamlit and Plotly."
)
