import html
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

# --- MOBILE-FIRST VIEWPORT, TOUCH LOCK & UI POLISH ---
st.markdown(
    """
    <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
    <style>
        /* Lock touch interactions to vertical scrolling and prevent pinch/double-tap zoom */
        html,
        body,
        .stApp,
        [data-testid="stAppViewContainer"],
        [data-testid="stMain"],
        .block-container {
            touch-action: pan-y !important;
            overscroll-behavior-x: none;
            -webkit-text-size-adjust: 100%;
        }

        /* Prevent Plotly charts from hijacking mobile scroll gestures */
        .stPlotlyChart,
        .js-plotly-plot,
        .js-plotly-plot .plot-container,
        .js-plotly-plot .svg-container,
        .js-plotly-plot * {
            touch-action: pan-y !important;
            pointer-events: none !important;
            user-select: none;
            -webkit-user-select: none;
        }

        /* Keep horizontal scrolling functional for wide tables and tab bars */
        [data-testid="stDataFrame"],
        [data-testid="stDataFrame"] *,
        [data-baseweb="tab-list"] {
            touch-action: pan-x pan-y !important;
        }

        /* Hide Streamlit chrome fluff while preserving sidebar toggle */
        #MainMenu,
        footer,
        [data-testid="stFooter"],
        [data-testid="stToolbar"],
        [data-testid="stDecoration"],
        [data-testid="stStatusWidget"] {
            visibility: hidden !important;
            display: none !important;
        }

        header[data-testid="stHeader"] {
            background: transparent !important;
            height: 2.25rem !important;
        }

        /* Tighten top/side padding and vertical whitespace */
        .block-container {
            padding-top: 1.5rem !important;
            padding-bottom: 1.5rem !important;
            padding-left: 1.1rem !important;
            padding-right: 1.1rem !important;
            max-width: 100% !important;
        }

        [data-testid="stVerticalBlock"] {
            gap: 0.65rem;
        }

        h1, h2, h3 {
            margin-top: 0.1rem !important;
            margin-bottom: 0.2rem !important;
            letter-spacing: -0.01em;
        }

        /* Compact native-feeling header */
        .app-title {
            font-size: 1.45rem;
            font-weight: 700;
            line-height: 1.2;
            margin: 0 0 0.15rem 0;
        }

        .app-subtitle {
            font-size: 0.82rem;
            opacity: 0.72;
            margin: 0 0 0.35rem 0;
        }

        /* Keep top action buttons (Refresh & Log Game) side-by-side on mobile */
        [data-testid="stHorizontalBlock"]:has([data-testid="stButton"]):has([data-testid="stLinkButton"]) {
            display: grid !important;
            grid-template-columns: repeat(2, minmax(0, 1fr)) !important;
            gap: 0.5rem !important;
            align-items: stretch !important;
        }

        [data-testid="stHorizontalBlock"]:has([data-testid="stButton"]):has([data-testid="stLinkButton"]) > [data-testid="stColumn"] {
            width: 100% !important;
            min-width: 0 !important;
            flex: unset !important;
        }

        [data-testid="stHorizontalBlock"]:has([data-testid="stButton"]):has([data-testid="stLinkButton"]) button,
        [data-testid="stHorizontalBlock"]:has([data-testid="stButton"]):has([data-testid="stLinkButton"]) a {
            white-space: nowrap !important;
            border-radius: 10px !important;
        }

        /* Responsive KPI card grid (6 cols desktop, 3 cols tablet, 2 cols mobile) */
        [data-testid="stHorizontalBlock"]:has([data-testid="stMetric"]) {
            display: grid !important;
            grid-template-columns: repeat(6, minmax(0, 1fr)) !important;
            gap: 0.55rem !important;
            align-items: stretch !important;
        }

        [data-testid="stHorizontalBlock"]:has([data-testid="stMetric"]) > [data-testid="stColumn"] {
            width: 100% !important;
            min-width: 0 !important;
            flex: unset !important;
        }

        /* Native mobile card styling for st.metric */
        [data-testid="stMetric"] {
            background-color: var(--secondary-background-color, rgba(22, 27, 34, 0.75));
            border: 1px solid rgba(148, 163, 184, 0.22);
            border-radius: 12px;
            padding: 0.65rem 0.8rem;
            box-shadow: 0 1px 2px rgba(0, 0, 0, 0.22);
            height: 100%;
            display: flex;
            flex-direction: column;
            justify-content: center;
        }

        [data-testid="stMetricLabel"] {
            font-size: 0.74rem !important;
            font-weight: 500;
            opacity: 0.78;
            white-space: nowrap;
            overflow: hidden;
            text-overflow: ellipsis;
        }

        [data-testid="stMetricLabel"] p {
            font-size: 0.74rem !important;
            margin-bottom: 0.1rem !important;
        }

        [data-testid="stMetricValue"] {
            font-size: 1.35rem !important;
            font-weight: 700 !important;
            line-height: 1.2 !important;
        }

        [data-testid="stMetricDelta"] {
            font-size: 0.72rem !important;
            margin-top: 0.1rem;
        }

        /* Clean, compact mobile tabs */
        [data-baseweb="tab-list"] {
            gap: 0.25rem;
            border-bottom: 1px solid rgba(148, 163, 184, 0.18);
            margin-bottom: 0.35rem;
            overflow-x: auto;
            scrollbar-width: none;
        }

        [data-baseweb="tab-list"]::-webkit-scrollbar {
            display: none;
        }

        [data-baseweb="tab"] {
            padding: 0.45rem 0.75rem !important;
            font-size: 0.88rem !important;
            font-weight: 600 !important;
            white-space: nowrap;
        }

        [data-baseweb="tab-panel"] {
            padding-top: 0.45rem !important;
        }

        /* Chart card framing */
        .chart-title {
            font-size: 0.98rem;
            font-weight: 600;
            margin: 0.15rem 0 0.2rem 0;
        }

        @media (max-width: 1100px) {
            [data-testid="stHorizontalBlock"]:has([data-testid="stMetric"]) {
                grid-template-columns: repeat(3, minmax(0, 1fr)) !important;
            }
        }

        @media (max-width: 768px) {
            .block-container {
                padding-top: 1.35rem !important;
                padding-bottom: 1.25rem !important;
                padding-left: 0.6rem !important;
                padding-right: 0.6rem !important;
            }

            [data-testid="stVerticalBlock"] {
                gap: 0.5rem;
            }

            .app-title {
                font-size: 1.25rem;
            }

            [data-testid="stHorizontalBlock"]:has([data-testid="stMetric"]) {
                grid-template-columns: repeat(2, minmax(0, 1fr)) !important;
                gap: 0.45rem !important;
            }

            [data-testid="stMetric"] {
                padding: 0.55rem 0.7rem;
                border-radius: 10px;
            }

            [data-testid="stMetricValue"] {
                font-size: 1.2rem !important;
            }

            [data-baseweb="tab"] {
                padding: 0.4rem 0.6rem !important;
                font-size: 0.84rem !important;
            }

            [data-testid="stHorizontalBlock"]:has([data-testid="stButton"]):has([data-testid="stLinkButton"]) {
                gap: 0.45rem !important;
            }

            [data-testid="stHorizontalBlock"]:has([data-testid="stButton"]):has([data-testid="stLinkButton"]) button,
            [data-testid="stHorizontalBlock"]:has([data-testid="stButton"]):has([data-testid="stLinkButton"]) a {
                font-size: 0.84rem !important;
                padding: 0.4rem 0.5rem !important;
            }
        }
    </style>
    """,
    unsafe_allow_html=True,
)

# --- STATIC PLOTLY CONFIGURATION & HELPER ---
STATIC_PLOT_CONFIG = {
    "staticPlot": True,
    "displayModeBar": False,
    "scrollZoom": False,
    "doubleClick": False,
    "responsive": True,
}


def render_static_chart(fig, height: int = 300, is_pie: bool = False, extra_layout=None):
    """Apply uniform static mobile-friendly styling and lock all axes."""
    layout_kwargs = dict(
        height=height,
        dragmode=False,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(size=12),
        margin=dict(l=6, r=10, t=10, b=10),
    )
    if extra_layout:
        layout_kwargs.update(extra_layout)

    fig.update_layout(**layout_kwargs)
    if not is_pie:
        fig.update_layout(xaxis_fixedrange=True, yaxis_fixedrange=True)
        fig.update_xaxes(fixedrange=True, automargin=True)
        fig.update_yaxes(fixedrange=True, automargin=True)

    st.plotly_chart(fig, width="stretch", config=STATIC_PLOT_CONFIG)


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

    pod_options = ["All"] + sorted(
        [p for p in df["Pod Type"].dropna().unique().tolist() if p and p.lower() != "nan"]
    )
    pod_filter = st.radio("Pod Type", pod_options, index=0)

    deck_filter = st.multiselect(
        "My Deck",
        options=sorted(df["My Deck"].dropna().unique().tolist()),
        default=[],
        placeholder="All Decks",
    )

    # Always include Bracket 2-4 + cEDH alongside any custom logged bracket labels
    base_brackets = ["Bracket 2", "Bracket 3", "Bracket 4", "cEDH"]
    logged_brackets = [
        b for b in df["Bracket"].dropna().unique().tolist() if b not in base_brackets and b.lower() != "nan" and b
    ]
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

# --- COMPACT HEADER & KPI CARDS ---
total_games = len(filtered)
active_filters = []
if pod_filter != "All":
    active_filters.append(pod_filter)
if deck_filter:
    active_filters.append(f"{len(deck_filter)} deck(s)")
if bracket_filter:
    active_filters.append(", ".join(bracket_filter))
if seat_filter:
    active_filters.append(", ".join(seat_filter))

subtitle = (
    f"Showing {total_games} of {len(df)} games · Filters: {' · '.join(active_filters)}"
    if active_filters
    else f"Live Google Sheets sync · {total_games} games logged"
)
st.markdown(
    f'<div class="app-title">Commander Metagame &amp; Stats</div>'
    f'<div class="app-subtitle">{html.escape(subtitle)}</div>',
    unsafe_allow_html=True,
)

# --- TOP QUICK ACTIONS ---
btn_col1, btn_col2 = st.columns(2, gap="small")
with btn_col1:
    if st.button("🔄 Refresh Data", key="top_refresh_btn", width="stretch"):
        st.cache_data.clear()
        st.rerun()
with btn_col2:
    st.link_button("➕ Log New Game", FORM_URL, width="stretch")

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
    range_len_str = f"{min_len}–{max_len}m range"
else:
    avg_len_str = "-"
    range_len_str = "No duration logged"

top_clock = (
    filtered["End Turn"].dropna().mode()[0]
    if total_games > 0 and "End Turn" in filtered.columns and not filtered["End Turn"].dropna().empty
    else "-"
)

k1, k2, k3, k4, k5, k6 = st.columns(6, gap="small")
k1.metric("Total Games", total_games)
k2.metric("Total Wins", total_wins)
k3.metric("Win Rate", f"{win_rate:.1f}%", f"{baseline_delta:+.1f}% vs 25%")
k4.metric("Losses / Draws", f"{total_losses} / {total_draws}")
k5.metric("Avg. Length", avg_len_str, range_len_str, delta_color="off")
k6.metric("Common Clock", f"Turns {top_clock}")

if total_games == 0:
    st.warning("No games match the current filter selection.")
    st.stop()

# --- TABBED MOBILE NAVIGATION ---
tab_overview, tab_decks, tab_matchups, tab_log = st.tabs(
    ["Overview", "Decks", "Matchups", "Game Log"]
)

# ==========================================
# TAB 1: OVERVIEW
# ==========================================
with tab_overview:
    col_ov1, col_ov2 = st.columns(2, gap="medium")

    with col_ov1:
        st.markdown('<div class="chart-title">Win rate by seat order</div>', unsafe_allow_html=True)
        seat_order = ["Seat 1", "Seat 2", "Seat 3", "Seat 4"]
        seat_df = (
            filtered[filtered["My Seat"].isin(seat_order)]
            .groupby("My Seat", as_index=False)
            .agg(Games=("Win_Num", "count"), Wins=("Win_Num", "sum"))
        )
        if not seat_df.empty:
            seat_df["Win Rate %"] = (seat_df["Wins"] / seat_df["Games"] * 100).round(1)
            seat_df["Label"] = seat_df.apply(
                lambda r: f"{r['Win Rate %']:.0f}%<br>({int(r['Wins'])}/{int(r['Games'])})", axis=1
            )
            fig_seat = px.bar(
                seat_df,
                x="My Seat",
                y="Win Rate %",
                text="Label",
                category_orders={"My Seat": seat_order},
                range_y=[0, 118],
            )
            fig_seat.update_traces(marker_color="#38bdf8", textposition="outside", cliponaxis=False)
            render_static_chart(
                fig_seat,
                height=290,
                extra_layout={"xaxis_title": None, "yaxis_title": "Win Rate %"},
            )
        else:
            st.info("No seat order data logged for this selection.")

    with col_ov2:
        st.markdown('<div class="chart-title">Games by win condition</div>', unsafe_allow_html=True)
        if "Win Condition" in filtered.columns:
            wc_clean = filtered.dropna(subset=["Win Condition"]).copy()
            wc_clean["Win Condition"] = wc_clean["Win Condition"].astype(str).str.strip()
            wc_clean = wc_clean[wc_clean["Win Condition"].ne("") & wc_clean["Win Condition"].str.lower().ne("nan")]
            wc_df = wc_clean.groupby("Win Condition", as_index=False).agg(Games=("Win_Num", "count"))
        else:
            wc_df = pd.DataFrame()

        if not wc_df.empty:
            fig_wc = px.pie(wc_df, names="Win Condition", values="Games", hole=0.52)
            fig_wc.update_traces(textposition="inside", textinfo="percent+value")
            render_static_chart(
                fig_wc,
                height=290,
                is_pie=True,
                extra_layout={
                    "legend": dict(
                        orientation="h",
                        yanchor="top",
                        y=-0.04,
                        xanchor="center",
                        x=0.5,
                        font=dict(size=11),
                    ),
                    "margin": dict(l=6, r=6, t=10, b=40),
                },
            )
        else:
            st.info("No win condition data logged for this selection.")

    if not valid_lengths.empty and "End Turn" in filtered.columns:
        clock_order = ["<6", "7-9", "10-12", "13+"]
        len_clock_df = (
            filtered.dropna(subset=["Game Length (Min)", "End Turn"])
            .groupby(["End Turn", "Result"], as_index=False)
            .agg(Avg_Min=("Game Length (Min)", "mean"), Games=("Game Length (Min)", "count"))
        )
        if not len_clock_df.empty:
            st.markdown('<div class="chart-title">Game length by turn clock &amp; result</div>', unsafe_allow_html=True)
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
                labels={"Avg_Min": "Avg Min", "End Turn": "End Turn"},
            )
            fig_len_clock.update_traces(texttemplate="%{text:.0f}m", textposition="outside", cliponaxis=False)
            render_static_chart(
                fig_len_clock,
                height=290,
                extra_layout={
                    "yaxis_range": [0, max(len_clock_df["Avg_Min"].max() * 1.24, 10)],
                    "xaxis_title": None,
                    "yaxis_title": "Avg Min",
                    "legend": dict(
                        orientation="h",
                        yanchor="bottom",
                        y=1.02,
                        xanchor="right",
                        x=1,
                        title_text="",
                    ),
                    "margin": dict(l=6, r=10, t=28, b=10),
                },
            )

# ==========================================
# TAB 2: DECKS
# ==========================================
with tab_decks:
    deck_df = (
        filtered.groupby("My Deck", as_index=False)
        .agg(
            Games=("Win_Num", "count"),
            Wins=("Win_Num", "sum"),
            Losses=("Loss_Num", "sum"),
            Draws=("Draw_Num", "sum"),
        )
    )
    deck_df["Win Rate %"] = (deck_df["Wins"] / deck_df["Games"] * 100).round(1)
    deck_df["Label"] = deck_df.apply(
        lambda r: f"{r['Win Rate %']:.1f}% ({int(r['Wins'])}/{int(r['Games'])})", axis=1
    )
    deck_chart_height = max(240, len(deck_df) * 42 + 50)

    col_d1, col_d2 = st.columns(2, gap="medium")

    with col_d1:
        st.markdown('<div class="chart-title">Win rate by deck</div>', unsafe_allow_html=True)
        fig_deck = px.bar(
            deck_df.sort_values("Win Rate %"),
            x="Win Rate %",
            y="My Deck",
            orientation="h",
            text="Label",
            color="Win Rate %",
            color_continuous_scale=["#ef4444", "#f59e0b", "#10b981"],
            range_x=[0, 128],
        )
        fig_deck.update_traces(textposition="outside", cliponaxis=False)
        render_static_chart(
            fig_deck,
            height=deck_chart_height,
            extra_layout={
                "showlegend": False,
                "coloraxis_showscale": False,
                "xaxis_title": "Win Rate %",
                "yaxis_title": None,
            },
        )

    with col_d2:
        if not valid_lengths.empty:
            st.markdown('<div class="chart-title">Average game length by deck (min)</div>', unsafe_allow_html=True)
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
                range_x=[0, max(len_deck_df["Avg_Min"].max() * 1.35, 10)],
                labels={"Avg_Min": "Avg Minutes", "My Deck": "Deck"},
            )
            fig_len_deck.update_traces(marker_color="#a78bfa", textposition="outside", cliponaxis=False)
            render_static_chart(
                fig_len_deck,
                height=max(240, len(len_deck_df) * 42 + 50),
                extra_layout={"xaxis_title": "Avg Minutes", "yaxis_title": None},
            )
        else:
            st.info("Log game durations to see average game length by deck.")

    st.markdown('<div class="chart-title">Deck summary</div>', unsafe_allow_html=True)
    deck_summary = deck_df[["My Deck", "Games", "Wins", "Losses", "Draws", "Win Rate %"]].copy()
    if not valid_lengths.empty:
        avg_by_deck = (
            filtered.dropna(subset=["Game Length (Min)"])
            .groupby("My Deck", as_index=False)["Game Length (Min)"]
            .mean()
            .rename(columns={"Game Length (Min)": "Avg Min"})
        )
        avg_by_deck["Avg Min"] = avg_by_deck["Avg Min"].round(0)
        deck_summary = deck_summary.merge(avg_by_deck, on="My Deck", how="left")

    st.dataframe(
        deck_summary.sort_values(["Win Rate %", "Games"], ascending=[False, False]),
        width="stretch",
        hide_index=True,
        column_config={
            "Win Rate %": st.column_config.NumberColumn("WR %", format="%.1f%%"),
            "Avg Min": st.column_config.NumberColumn("Avg Len", format="%d min"),
        },
    )

# ==========================================
# TAB 3: MATCHUPS
# ==========================================
with tab_matchups:
    col_m1, col_m2 = st.columns(2, gap="medium")

    with col_m1:
        st.markdown('<div class="chart-title">Mulligans vs win rate</div>', unsafe_allow_html=True)
        mull_order = ["0", "1", "2", "3+"]
        mull_df = (
            filtered[filtered["My Mulligans"].isin(mull_order)]
            .groupby("My Mulligans", as_index=False)
            .agg(Games=("Win_Num", "count"), Wins=("Win_Num", "sum"))
        )
        if not mull_df.empty:
            mull_df["Win Rate %"] = (mull_df["Wins"] / mull_df["Games"] * 100).round(1)
            mull_df["Label"] = mull_df.apply(
                lambda r: f"{r['Win Rate %']:.0f}%<br>({int(r['Wins'])}/{int(r['Games'])})", axis=1
            )
            fig_mull = px.bar(
                mull_df,
                x="My Mulligans",
                y="Win Rate %",
                text="Label",
                category_orders={"My Mulligans": mull_order},
                range_y=[0, 118],
            )
            fig_mull.update_traces(marker_color="#2dd4bf", textposition="outside", cliponaxis=False)
            render_static_chart(
                fig_mull,
                height=290,
                extra_layout={"xaxis_title": "Mulligans", "yaxis_title": "Win Rate %"},
            )
        else:
            st.info("No mulligan data logged for this selection.")

    with col_m2:
        st.markdown('<div class="chart-title">Win rate by bracket</div>', unsafe_allow_html=True)
        bracket_clean = filtered[
            filtered["Bracket"].ne("") & filtered["Bracket"].str.lower().ne("nan")
        ]
        bracket_df = (
            bracket_clean.groupby("Bracket", as_index=False)
            .agg(Games=("Win_Num", "count"), Wins=("Win_Num", "sum"))
        )
        if not bracket_df.empty:
            bracket_order = base_brackets + sorted(
                [b for b in bracket_df["Bracket"].unique().tolist() if b not in base_brackets]
            )
            bracket_df["Win Rate %"] = (bracket_df["Wins"] / bracket_df["Games"] * 100).round(1)
            bracket_df["Label"] = bracket_df.apply(
                lambda r: f"{r['Win Rate %']:.0f}%<br>({int(r['Wins'])}/{int(r['Games'])})", axis=1
            )
            fig_bracket = px.bar(
                bracket_df,
                x="Bracket",
                y="Win Rate %",
                text="Label",
                category_orders={"Bracket": bracket_order},
                range_y=[0, 118],
            )
            fig_bracket.update_traces(marker_color="#f59e0b", textposition="outside", cliponaxis=False)
            render_static_chart(
                fig_bracket,
                height=290,
                extra_layout={"xaxis_title": None, "yaxis_title": "Win Rate %"},
            )
        else:
            st.info("No bracket data logged for this selection.")

    pod_clean = filtered[filtered["Pod Type"].ne("") & filtered["Pod Type"].str.lower().ne("nan")]
    pod_df = (
        pod_clean.groupby("Pod Type", as_index=False)
        .agg(Games=("Win_Num", "count"), Wins=("Win_Num", "sum"))
    )
    if not pod_df.empty:
        st.markdown('<div class="chart-title">Win rate by pod type</div>', unsafe_allow_html=True)
        pod_df["Win Rate %"] = (pod_df["Wins"] / pod_df["Games"] * 100).round(1)
        pod_df["Label"] = pod_df.apply(
            lambda r: f"{r['Win Rate %']:.1f}% ({int(r['Wins'])}/{int(r['Games'])})", axis=1
        )
        fig_pod = px.bar(
            pod_df.sort_values("Win Rate %"),
            x="Win Rate %",
            y="Pod Type",
            orientation="h",
            text="Label",
            range_x=[0, 128],
        )
        fig_pod.update_traces(marker_color="#60a5fa", textposition="outside", cliponaxis=False)
        render_static_chart(
            fig_pod,
            height=max(180, len(pod_df) * 46 + 44),
            extra_layout={"xaxis_title": "Win Rate %", "yaxis_title": None},
        )

    if "Opponents / Pod Summary" in filtered.columns:
        opp_cols = [
            c
            for c in ["My Deck", "Bracket", "Result", "Win Condition", "Opponents / Pod Summary"]
            if c in filtered.columns
        ]
        opp_df = filtered[opp_cols].dropna(subset=["Opponents / Pod Summary"])
        opp_df = opp_df[opp_df["Opponents / Pod Summary"].astype(str).str.strip().ne("")]
        if not opp_df.empty:
            st.markdown('<div class="chart-title">Recent pod matchups</div>', unsafe_allow_html=True)
            st.dataframe(opp_df.iloc[::-1], width="stretch", hide_index=True)

# ==========================================
# TAB 4: GAME LOG
# ==========================================
with tab_log:
    st.markdown('<div class="chart-title">Recent game history</div>', unsafe_allow_html=True)
    st.caption(f"Showing {total_games} logged game{'s' if total_games != 1 else ''} (newest first)")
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
