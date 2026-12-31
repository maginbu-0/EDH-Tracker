import streamlit as st
import pandas as pd
import plotly.express as px

# --- PAGE CONFIG ---
st.set_page_config(
    page_title="MTG Commander Analytics",
    page_icon="🃏",
    layout="wide",
    initial_sidebar_state="auto",
)

# --- GOOGLE SHEET CONNECTION ---
SHEET_ID = st.secrets["SHEET_ID"]
GID = st.secrets["GID"]
CSV_URL = f"https://docs.google.com/spreadsheets/d/{SHEET_ID}/export?format=csv&gid={GID}"
FORM_URL = st.secrets["FORM_URL"]#

@st.cache_data(ttl=60)
def load_data(url: str) -> pd.DataFrame:
    df = pd.read_csv(url)
    df.columns = df.columns.str.strip()
    df = df.dropna(subset=["My Deck", "Result"])

    # Clean categorical fields
    df["Pod Type"] = df["Pod Type"].astype(str).str.strip()
    df["My Deck"] = df["My Deck"].astype(str).str.strip()
    df["Bracket"] = df["Bracket"].astype(str).str.strip()
    df["My Seat"] = df["My Seat"].astype(str).str.strip()
    df["My Mulligans"] = df["My Mulligans"].astype(str).str.strip()
    df["Result"] = df["Result"].astype(str).str.strip()

    # Numeric outcome flags
    df["Win_Num"] = (df["Result"] == "Win").astype(int)
    df["Loss_Num"] = (df["Result"] == "Loss").astype(int)
    df["Draw_Num"] = (df["Result"] == "Draw").astype(int)

    # Parse Game Length (Min) safely
    if "Game Length (Min)" in df.columns:
        df["Game Length (Min)"] = pd.to_numeric(df["Game Length (Min)"], errors="coerce")
    else:
        df["Game Length (Min)"] = pd.NA

    return df

df = load_data(CSV_URL)

# --- SIDEBAR / RESPONSIVE FILTERS ---
with st.sidebar:
    st.title("MTG Commander Analytics")
    st.caption(f"● Synced live with Google Sheets ({len(df)} total games)")

    pod_options = ["All"] + sorted(df["Pod Type"].dropna().unique().tolist())
    pod_filter = st.radio("Pod Type", pod_options, index=0)

    deck_filter = st.multiselect(
        "My Deck",
        options=sorted(df["My Deck"].dropna().unique().tolist()),
        default=[],
        placeholder="All Decks",
    )

    # Always include Bracket 2-4 + cEDH alongside any custom logged bracket labels
    base_brackets = ["Bracket 2", "Bracket 3", "Bracket 4", "cEDH"]
    logged_brackets = [b for b in df["Bracket"].dropna().unique().tolist() if b not in base_brackets and b != "nan"]
    bracket_filter = st.multiselect(
        "Bracket",
        options=base_brackets + sorted(logged_brackets),
        default=[],
        placeholder="All Brackets",
    )

    seat_filter = st.multiselect(
        "Seat Order",
        options=["Seat 1", "Seat 2", "Seat 3", "Seat 4"],
        default=[],
        placeholder="All Seats",
    )

    if st.button("Refresh Google Sheet data", icon=":material/refresh:", width="stretch"):
        st.cache_data.clear()
        st.rerun()

    st.link_button("Log new game (Google Form)", FORM_URL, icon=":material/add_circle:", width="stretch")

# --- APPLY FILTERS ---
filtered = df.copy()
if pod_filter != "All":
    filtered = filtered[filtered["Pod Type"] == pod_filter]
if deck_filter:
    filtered = filtered[filtered["My Deck"].isin(deck_filter)]
if bracket_filter:
    filtered = filtered[filtered["Bracket"].isin(bracket_filter)]
if seat_filter:
    filtered = filtered[filtered["My Seat"].isin(seat_filter)]

# --- HEADER & KPI CARDS ---
st.header("Commander Metagame & Stats Dashboard")
st.caption("Live Python analytics engine synced directly with Google Sheets")

total_games = len(filtered)
total_wins = int(filtered["Win_Num"].sum())
total_losses = int(filtered["Loss_Num"].sum())
total_draws = int(filtered["Draw_Num"].sum())
win_rate = (total_wins / total_games * 100) if total_games > 0 else 0.0
baseline_delta = win_rate - 25.0

valid_lengths = filtered["Game Length (Min)"].dropna()
if not valid_lengths.empty:
    avg_len = valid_lengths.mean()
    min_len = int(valid_lengths.min())
    max_len = int(valid_lengths.max())
    avg_len_str = f"{avg_len:.0f} min"
    range_len_str = f"{min_len}–{max_len} min range"
else:
    avg_len_str = "-"
    range_len_str = "No duration logged"

top_clock = (
    filtered["End Turn"].dropna().mode()[0]
    if total_games > 0 and not filtered["End Turn"].dropna().empty
    else "-"
)

k1, k2, k3, k4, k5, k6 = st.columns(6)
k1.metric("Total Games", total_games)
k2.metric("Total Wins", total_wins, f"{win_rate:.1f}% Win Rate")
k3.metric("Losses / Draws", f"{total_losses} / {total_draws}")
k4.metric("vs 25% Baseline", f"{baseline_delta:+.1f}%", delta=f"{baseline_delta:+.1f}%")
k5.metric("Avg. Game Length", avg_len_str, range_len_str)
k6.metric("Most Common Clock", f"Turns {top_clock}")

st.space("small")

if total_games == 0:
    st.warning("No games match the current filter selection.")
    st.stop()

# --- ROW 1 CHARTS: DECK WIN RATE & SEAT ORDER ---
col1, col2 = st.columns(2)

with col1:
    st.subheader("Win rate by deck")
    deck_df = (
        filtered.groupby("My Deck", as_index=False)
        .agg(Games=("Win_Num", "count"), Wins=("Win_Num", "sum"))
    )
    deck_df["Win Rate %"] = (deck_df["Wins"] / deck_df["Games"] * 100).round(1)
    deck_df["Label"] = deck_df.apply(lambda r: f"{r['Win Rate %']}% ({int(r['Wins'])}/{int(r['Games'])})", axis=1)
    fig_deck = px.bar(
        deck_df.sort_values("Win Rate %"),
        x="Win Rate %",
        y="My Deck",
        orientation="h",
        text="Label",
        color="Win Rate %",
        color_continuous_scale=["#ef4444", "#f59e0b", "#10b981"],
        range_x=[0, 112],
    )
    fig_deck.update_traces(textposition="outside")
    fig_deck.update_layout(height=320, showlegend=False, coloraxis_showscale=False, margin=dict(l=10, r=10, t=10, b=10))
    st.plotly_chart(fig_deck, width="stretch")

with col2:
    st.subheader("Win rate by seat order")
    seat_order = ["Seat 1", "Seat 2", "Seat 3", "Seat 4"]
    seat_df = (
        filtered.groupby("My Seat", as_index=False)
        .agg(Games=("Win_Num", "count"), Wins=("Win_Num", "sum"))
    )
    seat_df["Win Rate %"] = (seat_df["Wins"] / seat_df["Games"] * 100).round(1)
    seat_df["Label"] = seat_df.apply(lambda r: f"{r['Win Rate %']}% ({int(r['Wins'])}/{int(r['Games'])})", axis=1)
    fig_seat = px.bar(
        seat_df,
        x="My Seat",
        y="Win Rate %",
        text="Label",
        category_orders={"My Seat": seat_order},
        range_y=[0, 112],
    )
    fig_seat.update_traces(marker_color="#38bdf8", textposition="outside")
    fig_seat.update_layout(height=320, margin=dict(l=10, r=10, t=10, b=10))
    st.plotly_chart(fig_seat, width="stretch")

# --- ROW 2 CHARTS: MULLIGANS & WIN CONDITION ---
col3, col4 = st.columns(2)

with col3:
    st.subheader("Mulligans vs win rate")
    mull_order = ["0", "1", "2", "3+"]
    mull_df = (
        filtered.groupby("My Mulligans", as_index=False)
        .agg(Games=("Win_Num", "count"), Wins=("Win_Num", "sum"))
    )
    mull_df["Win Rate %"] = (mull_df["Wins"] / mull_df["Games"] * 100).round(1)
    mull_df["Label"] = mull_df.apply(lambda r: f"{r['Win Rate %']}% ({int(r['Wins'])}/{int(r['Games'])})", axis=1)
    fig_mull = px.bar(
        mull_df,
        x="My Mulligans",
        y="Win Rate %",
        text="Label",
        category_orders={"My Mulligans": mull_order},
        range_y=[0, 112],
    )
    fig_mull.update_traces(marker_color="#2dd4bf", textposition="outside")
    fig_mull.update_layout(height=320, margin=dict(l=10, r=10, t=10, b=10))
    st.plotly_chart(fig_mull, width="stretch")

with col4:
    st.subheader("Games by win condition")
    wc_df = filtered.groupby("Win Condition", as_index=False).agg(Games=("Win_Num", "count"))
    fig_wc = px.pie(wc_df, names="Win Condition", values="Games", hole=0.55)
    fig_wc.update_layout(height=320, margin=dict(l=10, r=10, t=10, b=10))
    st.plotly_chart(fig_wc, width="stretch")

# --- ROW 3 CHARTS: GAME LENGTH ANALYTICS ---
if not valid_lengths.empty:
    col5, col6 = st.columns(2)

    with col5:
        st.subheader("Average game length by deck (min)")
        len_deck_df = (
            filtered.dropna(subset=["Game Length (Min)"])
            .groupby("My Deck", as_index=False)
            .agg(
                Avg_Min=("Game Length (Min)", "mean"),
                Min_Min=("Game Length (Min)", "min"),
                Max_Min=("Game Length (Min)", "max"),
                Games=("Game Length (Min)", "count"),
            )
        )
        len_deck_df["Avg_Min"] = len_deck_df["Avg_Min"].round(1)
        len_deck_df["Label"] = len_deck_df.apply(
            lambda r: f"{r['Avg_Min']:.0f}m ({int(r['Min_Min'])}–{int(r['Max_Min'])}m)", axis=1
        )
        fig_len_deck = px.bar(
            len_deck_df.sort_values("Avg_Min"),
            x="Avg_Min",
            y="My Deck",
            orientation="h",
            text="Label",
            range_x=[0, len_deck_df["Avg_Min"].max() * 1.25],
            labels={"Avg_Min": "Average Duration (Minutes)", "My Deck": "Deck"},
        )
        fig_len_deck.update_traces(marker_color="#a78bfa", textposition="outside")
        fig_len_deck.update_layout(height=320, margin=dict(l=10, r=10, t=10, b=10))
        st.plotly_chart(fig_len_deck, width="stretch")

    with col6:
        st.subheader("Game length by turn clock & result")
        clock_order = ["<6", "7-9", "10-12", "13+"]
        len_clock_df = (
            filtered.dropna(subset=["Game Length (Min)", "End Turn"])
            .groupby(["End Turn", "Result"], as_index=False)
            .agg(Avg_Min=("Game Length (Min)", "mean"), Games=("Game Length (Min)", "count"))
        )
        len_clock_df["Avg_Min"] = len_clock_df["Avg_Min"].round(0)
        fig_len_clock = px.bar(
            len_clock_df,
            x="End Turn",
            y="Avg_Min",
            color="Result",
            barmode="group",
            text="Avg_Min",
            category_orders={"End Turn": clock_order, "Result": ["Win", "Loss", "Draw"]},
            color_discrete_map={"Win": "#10b981", "Loss": "#ef4444", "Draw": "#94a3b8"},
            labels={"Avg_Min": "Avg Minutes", "End Turn": "End Turn Window"},
        )
        fig_len_clock.update_traces(texttemplate="%{text:.0f}m", textposition="outside")
        fig_len_clock.update_layout(
            height=320,
            yaxis_range=[0, len_clock_df["Avg_Min"].max() * 1.22],
            margin=dict(l=10, r=10, t=10, b=10),
        )
        st.plotly_chart(fig_len_clock, width="stretch")

# --- RECENT GAME HISTORY ---
st.subheader("Recent game history")
display_cols = [
    "Timestamp",
    "My Deck",
    "Bracket",
    "My Seat",
    "My Mulligans",
    "Result",
    "End Turn",
    "Game Length (Min)",
    "Win Condition",
    "Opponents / Pod Summary",
    "Notes",
]
available_cols = [c for c in display_cols if c in filtered.columns]
st.dataframe(
    filtered[available_cols].iloc[::-1],
    width="stretch",
    hide_index=True,
    column_config={
        "Game Length (Min)": st.column_config.NumberColumn("Length", format="%d min"),
    },
)