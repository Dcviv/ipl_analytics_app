#streamlit run app.py
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from scipy import stats
import warnings
warnings.filterwarnings('ignore')

# ─────────────────────────────────────────────
# PAGE CONFIGURATION
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="IPL Analytics App",
    page_icon="🏏",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ─────────────────────────────────────────────
# CUSTOM CSS 
# ─────────────────────────────────────────────
st.markdown("""
    <style>
    .main { background-color: #f8f9fa; }
    .block-container { padding-top: 1.5rem; }
    h1 { color: #1F3864; }
    h2 { color: #2E5FA3; }
    h3 { color: #404040; }
    .stMetric {
        background-color: white;
        border: 1px solid #e0e0e0;
        border-radius: 8px;
        padding: 12px;
    }
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
    }
    .stTabs [data-baseweb="tab"] {
        background-color: white;
        border-radius: 6px;
        padding: 8px 20px;
        font-weight: 600;
    }
    </style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────
# DATA LOADING — cached so it only loads once
# ─────────────────────────────────────────────
@st.cache_data
def load_data():
    matches = pd.read_csv('data/matches.csv')
    deliveries = pd.read_csv('data/deliveries.csv')

    # Clean season
    matches['season'] = matches['season'].apply(
        lambda x: int(str(x)[:4])
    )

    # Convert date
    matches['date'] = pd.to_datetime(matches['date'])

    # Standardise team names
    team_name_map = {
        'Delhi Daredevils'              : 'Delhi Capitals',
        'Deccan Chargers'               : 'Sunrisers Hyderabad',
        'Rising Pune Supergiant'        : 'Rising Pune Supergiants',
        'Kings XI Punjab'               : 'Punjab Kings',
        'Royal Challengers Bangalore'   : 'Royal Challengers Bengaluru',
    }
    for col in ['team1', 'team2', 'winner', 'toss_winner']:
        matches[col] = matches[col].replace(team_name_map)
    for col in ['batting_team', 'bowling_team']:
        deliveries[col] = deliveries[col].replace(team_name_map)


    # Standardise venue names
    venue_name_map = {
        # Wankhede
        'Wankhede Stadium, Mumbai'          : 'Wankhede Stadium',
        'Wankhede Stadium Mumbai'           : 'Wankhede Stadium',

        # Chinnaswamy
        'M Chinnaswamy Stadium'             : 'M. Chinnaswamy Stadium',
        'M.Chinnaswamy Stadium'             : 'M. Chinnaswamy Stadium',
        'Royal Challengers Bangalore, M. Chinnaswamy Stadium' : 'M. Chinnaswamy Stadium',

        # Eden Gardens
        'Eden Gardens, Kolkata'             : 'Eden Gardens',

        # Feroz Shah Kotla / Arun Jaitley
        'Feroz Shah Kotla'                  : 'Arun Jaitley Stadium',
        'Feroz Shah Kotla Ground'           : 'Arun Jaitley Stadium',
        'Arun Jaitley Stadium, Delhi'       : 'Arun Jaitley Stadium',
        'Delhi & District Cricket Association Stadium' : 'Arun Jaitley Stadium',

        # Chepauk
        'MA Chidambaram Stadium, Chepauk'   : 'MA Chidambaram Stadium',
        'MA Chidambaram Stadium, Chepauk, Chennai' : 'MA Chidambaram Stadium',

        # Rajiv Gandhi
        'Rajiv Gandhi International Stadium, Uppal' : 'Rajiv Gandhi International Stadium',
        'Rajiv Gandhi International Stadium, Uppal, Hyderabad' : 'Rajiv Gandhi International Stadium',

        # Sawai Mansingh
        'Sawai Mansingh Stadium, Jaipur'    : 'Sawai Mansingh Stadium',

        # Punjab Cricket Association
        'Punjab Cricket Association IS Bindra Stadium, Mohali' : 'Punjab Cricket Association Stadium',
        'Punjab Cricket Association Stadium, Mohali' : 'Punjab Cricket Association Stadium',
        'Punjab Cricket Association IS Bindra Stadium' : 'Punjab Cricket Association Stadium',

        # Brabourne
        'Brabourne Stadium, Mumbai'         : 'Brabourne Stadium',

        # DY Patil
        'DY Patil Stadium, Mumbai'          : 'DY Patil Stadium',
        'Dr DY Patil Sports Academy'        : 'DY Patil Stadium',
        'Dr DY Patil Sports Academy, Mumbai': 'DY Patil Stadium',

        # Narendra Modi / Sardar Patel
        'Narendra Modi Stadium, Ahmedabad'  : 'Narendra Modi Stadium',
        'Sardar Patel Stadium, Motera'      : 'Narendra Modi Stadium',

        # Newlands and overseas
        'SuperSport Park'                   : 'SuperSport Park, Centurion',
    }
    matches['venue'] = matches['venue'].replace(venue_name_map)


    # Valid matches only
    matches_valid = matches.dropna(subset=['winner'])

    # Add phase to deliveries
    def get_phase(over):
        if over <= 5:   return 'Powerplay (1–6)'
        elif over <= 14: return 'Middle (7–15)'
        else:            return 'Death (16–20)'
    deliveries['phase'] = deliveries['over'].apply(get_phase)

    return matches, matches_valid, deliveries

matches, matches_valid, deliveries = load_data()

# ─────────────────────────────────────────────
# TEAM COLOURS
# ─────────────────────────────────────────────
TEAM_COLORS = {
    'Mumbai Indians'                : '#004BA0',
    'Chennai Super Kings'           : '#FDB913',
    'Kolkata Knight Riders'         : '#3A225D',
    'Royal Challengers Bengaluru'   : '#EC1C24',
    'Sunrisers Hyderabad'           : '#F7A721',
    'Delhi Capitals'                : '#0078BC',
    'Rajasthan Royals'              : '#EA1A85',
    'Punjab Kings'                  : '#ED1B24',
    'Gujarat Titans'                : '#1C4E9D',
    'Lucknow Super Giants'          : '#A72056',
}

ALL_TEAMS = sorted(matches['team1'].unique().tolist())

# ─────────────────────────────────────────────
# APP HEADER
# ─────────────────────────────────────────────
st.markdown("""
    <h1 style='text-align:center; color:#1F3864;'>
        🏏 IPL Analytics Dashboard
    </h1>
    <p style='text-align:center; color:#666; font-size:16px;'>
        16 Seasons • 1,095 Matches • 260,000+ Balls • 2008–2024
    </p>
    <hr style='border:1px solid #e0e0e0; margin-bottom:20px;'>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────
# TABS
# ─────────────────────────────────────────────
tab1, tab2, tab3, tab4 = st.tabs([
    "📊  Match & Team Analysis",
    "🏆  Dream Team Builder",
    "🔬  Hypothesis Testing",
    "👤  Player Analyzer"
])

# ═════════════════════════════════════════════
# TAB 1 — MATCH & TEAM ANALYSIS
# ═════════════════════════════════════════════
with tab1:

    st.markdown("###  Filters")

    col_f1, col_f2, col_f3 = st.columns(3)

    with col_f1:
        season_range = st.slider(
            "Season Range",
            min_value=int(matches['season'].min()),
            max_value=int(matches['season'].max()),
            value=(int(matches['season'].min()),
                   int(matches['season'].max()))
        )

    with col_f2:
        selected_teams = st.multiselect(
            "Filter by Team (leave blank for all)",
            options=ALL_TEAMS,
            default=[]
        )

    with col_f3:
        selected_venue = st.selectbox(
            "Filter by Venue (optional)",
            options=['All Venues'] + sorted(matches['venue'].unique().tolist())
        )

    # Apply filters
    filtered = matches_valid[
        (matches_valid['season'] >= season_range[0]) &
        (matches_valid['season'] <= season_range[1])
    ]
    if selected_teams:
        filtered = filtered[
            (filtered['team1'].isin(selected_teams)) |
            (filtered['team2'].isin(selected_teams))
        ]
    if selected_venue != 'All Venues':
        filtered = filtered[filtered['venue'] == selected_venue]

    st.markdown("---")

    # ── KPI CARDS ──
    st.markdown("### 📈 Overview")
    k1, k2, k3, k4, k5 = st.columns(5)

    toss_won_match = (
        filtered['toss_winner'] == filtered['winner']
    ).mean() * 100

    bat_first_wins = filtered[
        filtered['toss_decision'] == 'bat'
    ].apply(lambda x: x['toss_winner'] == x['winner'], axis=1).mean() * 100

    k1.metric("Total Matches", f"{len(filtered):,}")
    k2.metric("Teams", filtered['team1'].nunique())
    k3.metric("Venues", filtered['venue'].nunique())
    k4.metric("Toss Win → Match Win", f"{toss_won_match:.1f}%")
    k5.metric("Bat First Win %", f"{bat_first_wins:.1f}%")

    st.markdown("---")

    # ── ROW 1: Team Wins + Head to Head ──
    st.markdown("### 🏆 Team Performance")
    r1c1, r1c2 = st.columns(2)

    with r1c1:
        team_wins = filtered['winner'].value_counts().reset_index()
        team_wins.columns = ['team', 'wins']
        team_wins['color'] = team_wins['team'].map(TEAM_COLORS).fillna('#95a5a6')

        fig_wins = px.bar(
            team_wins, x='wins', y='team',
            orientation='h',
            color='team',
            color_discrete_map=TEAM_COLORS,
            title='Total Wins by Team',
            labels={'wins': 'Wins', 'team': ''},
            text='wins'
        )
        fig_wins.update_traces(textposition='outside')
        fig_wins.update_layout(
            showlegend=False,
            yaxis={'categoryorder': 'total ascending'},
            height=450,
            plot_bgcolor='white'
        )
        st.plotly_chart(fig_wins, use_container_width=True)

    with r1c2:
        st.markdown("#### Head-to-Head Record")
        h2h_teams = st.columns(2)
        with h2h_teams[0]:
            h2h_team1 = st.selectbox("Team 1", ALL_TEAMS,
                                      index=ALL_TEAMS.index('Mumbai Indians')
                                      if 'Mumbai Indians' in ALL_TEAMS else 0,
                                      key='h2h1')
        with h2h_teams[1]:
            h2h_team2 = st.selectbox("Team 2",
                                      [t for t in ALL_TEAMS if t != h2h_team1],
                                      index=0, key='h2h2')

        h2h = filtered[
            ((filtered['team1'] == h2h_team1) & (filtered['team2'] == h2h_team2)) |
            ((filtered['team1'] == h2h_team2) & (filtered['team2'] == h2h_team1))
        ]

        if len(h2h) > 0:
            t1_wins = (h2h['winner'] == h2h_team1).sum()
            t2_wins = (h2h['winner'] == h2h_team2).sum()

            fig_h2h = go.Figure(data=[go.Pie(
                labels=[h2h_team1, h2h_team2],
                values=[t1_wins, t2_wins],
                hole=0.5,
                marker_colors=[
                    TEAM_COLORS.get(h2h_team1, '#3498db'),
                    TEAM_COLORS.get(h2h_team2, '#e74c3c')
                ]
            )])
            fig_h2h.update_layout(
                title=f'{h2h_team1} vs {h2h_team2}<br>'
                      f'({len(h2h)} matches)',
                height=350,
                showlegend=True
            )
            st.plotly_chart(fig_h2h, use_container_width=True)
            hc1, hc2, hc3 = st.columns(3)
            hc1.metric("Total Matches", len(h2h))
            hc2.metric(f"{h2h_team1[:10]} Wins", t1_wins)
            hc3.metric(f"{h2h_team2[:10]} Wins", t2_wins)
        else:
            st.info("No matches found for this combination in the selected filters.")

    st.markdown("---")

    # ── ROW 2: Toss Analysis + Phase Run Rates ──
    st.markdown("### 🎲 Toss & Match Phase Analysis")
    r2c1, r2c2 = st.columns(2)

    with r2c1:
        toss_data = pd.DataFrame({
            'Outcome': ['Toss Winner Won', 'Toss Winner Lost'],
            'Count': [
                (filtered['toss_winner'] == filtered['winner']).sum(),
                (filtered['toss_winner'] != filtered['winner']).sum()
            ]
        })
        fig_toss = px.pie(
            toss_data, values='Count', names='Outcome',
            hole=0.45,
            color_discrete_sequence=[ '#e74c3c', '#27ae60'],
            title='Does Winning the Toss Help?'
        )
        fig_toss.update_layout(height=380, plot_bgcolor='white')
        st.plotly_chart(fig_toss, use_container_width=True)

    with r2c2:
        # Filter deliveries by season range
        del_filtered = deliveries.merge(
            filtered[['id', 'season']], left_on='match_id', right_on='id'
        )
        fi_del = del_filtered[del_filtered['inning'] == 1]

        phase_runs = fi_del.groupby('phase')['total_runs'].mean() * 6
        phase_runs = phase_runs.reindex([
            'Powerplay (1–6)', 'Middle (7–15)', 'Death (16–20)'
        ])

        fig_phase = px.bar(
            x=phase_runs.index,
            y=phase_runs.values,
            color=phase_runs.index,
            color_discrete_sequence=['#2ecc71', '#3498db', '#e74c3c'],
            title='Average Run Rate by Match Phase (RPO)',
            labels={'x': 'Phase', 'y': 'Run Rate (RPO)'},
            text=[f'{v:.2f}' for v in phase_runs.values]
        )
        fig_phase.update_traces(textposition='outside')
        fig_phase.update_layout(
            showlegend=False, height=380,
            plot_bgcolor='white'
        )
        st.plotly_chart(fig_phase, use_container_width=True)

    st.markdown("---")

    # ── ROW 3: Season Trend ──
    st.markdown("### 📈 Season-wise Scoring Trend")

    season_scores = fi_del.groupby(
        ['season', 'match_id']
    )['total_runs'].sum().reset_index()
    season_avg = season_scores.groupby('season')['total_runs'].mean().reset_index()
    season_avg.columns = ['season', 'avg_score']

    fig_trend = px.line(
        season_avg, x='season', y='avg_score',
        markers=True,
        title='Average 1st Innings Score by Season',
        labels={'season': 'Season', 'avg_score': 'Avg Score'},
        color_discrete_sequence=['#e74c3c'],
        text='avg_score'
    )
    fig_trend.update_traces(
        texttemplate='%{text:.0f}',
        textposition='top center',
        line=dict(width=2.5),
        marker=dict(size=8)
    )
    fig_trend.update_layout(
        height=380, plot_bgcolor='white',
        xaxis=dict(tickmode='linear', dtick=1)
    )
    st.plotly_chart(fig_trend, use_container_width=True)




    # ═════════════════════════════════════════════
# TAB 2 — DREAM TEAM BUILDER
# ═════════════════════════════════════════════
with tab2:

    st.markdown("### 🏆 Build the Optimal XI")
    st.markdown(
        "Select two teams and a venue — the app builds the best possible "
        "XI using a composite performance score weighted by career stats, "
        "venue performance, head-to-head record, and recent form."
    )
    st.markdown("---")

    # ── FILTERS ──
    dt_c1, dt_c2, dt_c3 = st.columns(3)
    with dt_c1:
        dt_team1 = st.selectbox(
            "Team 1", ALL_TEAMS,
            index=ALL_TEAMS.index('Mumbai Indians')
            if 'Mumbai Indians' in ALL_TEAMS else 0,
            key='dt_team1'
        )
    with dt_c2:
        dt_team2 = st.selectbox(
            "Team 2",
            [t for t in ALL_TEAMS if t != dt_team1],
            index=0, key='dt_team2'
        )
    with dt_c3:
        dt_venue = st.selectbox(
            "Venue",
            sorted(matches['venue'].unique().tolist()),
            key='dt_venue'
        )

    # ── WEIGHT CUSTOMISATION ──
    with st.expander("⚙️ Customise Scoring Weights (Optional)"):
        st.markdown("Adjust how much each factor contributes to the player score:")
        wc1, wc2 = st.columns(2)

        with wc1:
            st.markdown("**Batting Weights**")
            w_bat_avg    = st.slider("Batting Average",      0.0, 1.0, 0.30, 0.05, key="w_bat_avg")
            w_bat_sr     = st.slider("Strike Rate",          0.0, 1.0, 0.25, 0.05, key="w_bat_sr")
            w_bat_venue  = st.slider("Performance at Venue", 0.0, 1.0, 0.20, 0.05, key="w_bat_venue")
            w_bat_vs     = st.slider("Vs Opposition",        0.0, 1.0, 0.15, 0.05, key="w_bat_vs")
            w_bat_form   = st.slider("Recent Form",          0.0, 1.0, 0.10, 0.05, key="w_bat_form")
        with wc2:
            st.markdown("**Bowling Weights**")
            w_bowl_wkts  = st.slider("Wickets",              0.0, 1.0, 0.30, 0.05, key="w_bowl_wkts")
            w_bowl_econ  = st.slider("Economy (inverted)",   0.0, 1.0, 0.25, 0.05, key="w_bowl_econ")
            w_bowl_venue = st.slider("Performance at Venue", 0.0, 1.0, 0.20, 0.05, key="w_bowl_venue")
            w_bowl_vs    = st.slider("Vs Opposition",        0.0, 1.0, 0.15, 0.05, key="w_bowl_vs")
            w_bowl_form  = st.slider("Recent Form",          0.0, 1.0, 0.10, 0.05, key="w_bowl_form")


    build_btn = st.button("🚀 Build Dream Team", type="primary")

    if build_btn:
        with st.spinner("Calculating composite scores..."):

            # ── STEP 1: get all players from these two teams ──
            team_matches = matches[
                (matches['team1'].isin([dt_team1, dt_team2])) |
                (matches['team2'].isin([dt_team1, dt_team2]))
            ]
            team_del = deliveries.merge(
                team_matches[['id', 'season', 'venue']],
                left_on='match_id', right_on='id'
            )
            venue_del = deliveries.merge(
                matches[matches['venue'] == dt_venue][['id', 'season']],
                left_on='match_id', right_on='id'
            )
            vs_del = deliveries.merge(
                matches[
                    ((matches['team1'] == dt_team1) & (matches['team2'] == dt_team2)) |
                    ((matches['team1'] == dt_team2) & (matches['team2'] == dt_team1))
                ][['id', 'season']],
                left_on='match_id', right_on='id'
            )

            # ──  normalise to 0–1 ──
            def normalise(series):
                mn, mx = series.min(), series.max()
                if mx == mn:
                    return series * 0
                return (series - mn) / (mx - mn)

            # ──  recent form score (exponential decay) ──
            def recent_form_batting(player, all_del):
                seasons = sorted(all_del['season'].unique())
                weights = np.exp(
                    np.linspace(0, 1, len(seasons))
                )
                score = 0
                total_w = 0
                for w, s in zip(weights, seasons):
                    s_del = all_del[
                        (all_del['batter'] == player) &
                        (all_del['season'] == s)
                    ]
                    if len(s_del) >= 10:
                        score += w * s_del['batsman_runs'].sum()
                        total_w += w
                return score / total_w if total_w > 0 else 0

            def recent_form_bowling(player, all_del):
                seasons = sorted(all_del['season'].unique())
                weights = np.exp(np.linspace(0, 1, len(seasons)))
                score = 0
                total_w = 0
                for w, s in zip(weights, seasons):
                    s_del = all_del[
                        (all_del['bowler'] == player) &
                        (all_del['season'] == s)
                    ]
                    if len(s_del) >= 10:
                        wkts = s_del['is_wicket'].sum()
                        econ = s_del['total_runs'].sum() / (len(s_del) / 6 + 0.001)
                        score += w * (wkts * 10 - econ)
                        total_w += w
                return score / total_w if total_w > 0 else 0

            # ── STEP 2: BATTER SCORES ──
            # Career stats
            career_bat = deliveries.groupby('batter').agg(
                runs=('batsman_runs', 'sum'),
                balls=('batsman_runs', 'count'),
                innings=('match_id', 'nunique')
            ).reset_index()
            career_bat = career_bat[career_bat['balls'] >= 100]
            career_bat['average']     = career_bat['runs'] / career_bat['innings']
            career_bat['strike_rate'] = career_bat['runs'] / career_bat['balls'] * 100

            # Venue batting stats
            venue_bat = venue_del.groupby('batter').agg(
                venue_runs=('batsman_runs', 'sum'),
                venue_balls=('batsman_runs', 'count')
            ).reset_index()
            venue_bat['venue_sr'] = (
                venue_bat['venue_runs'] / venue_bat['venue_balls'] * 100
            )

            # Vs opposition batting stats
            vs_bat = vs_del.groupby('batter').agg(
                vs_runs=('batsman_runs', 'sum'),
                vs_balls=('batsman_runs', 'count')
            ).reset_index()
            vs_bat['vs_sr'] = (
                vs_bat['vs_runs'] / vs_bat['vs_balls'] * 100
            )

            # Merge all batting stats
            batter_scores = career_bat.merge(
                venue_bat[['batter', 'venue_runs', 'venue_sr']],
                on='batter', how='left'
            ).merge(
                vs_bat[['batter', 'vs_runs', 'vs_sr']],
                on='batter', how='left'
            ).fillna(0)

            # Recent form
            batter_scores['form'] = batter_scores['batter'].apply(
                lambda p: recent_form_batting(p, team_del)
            )

            # Normalise each component
            batter_scores['n_avg']   = normalise(batter_scores['average'])
            batter_scores['n_sr']    = normalise(batter_scores['strike_rate'])
            batter_scores['n_venue'] = normalise(batter_scores['venue_sr'])
            batter_scores['n_vs']    = normalise(batter_scores['vs_sr'])
            batter_scores['n_form']  = normalise(batter_scores['form'])

            # Composite score
            batter_scores['CPS'] = (
                w_bat_avg   * batter_scores['n_avg']   +
                w_bat_sr    * batter_scores['n_sr']    +
                w_bat_venue * batter_scores['n_venue'] +
                w_bat_vs    * batter_scores['n_vs']    +
                w_bat_form  * batter_scores['n_form']
            )
            batter_scores['role'] = 'Batter'

            # ── STEP 3: BOWLER SCORES ──
            # Filter out run outs for wicket counts
            valid_wickets = deliveries[
                ~deliveries['dismissal_kind'].isin(
                    ['run out', 'retired hurt', 'obstructing the field']
                )
            ]

            career_bowl = deliveries.groupby('bowler').agg(
                balls_bowled=('total_runs', 'count'),
                runs_conceded=('total_runs', 'sum'),
            ).reset_index()
            wkts_df = valid_wickets.groupby('bowler')['is_wicket'].sum().reset_index()
            wkts_df.columns = ['bowler', 'wickets']
            career_bowl = career_bowl.merge(wkts_df, on='bowler', how='left').fillna(0)
            career_bowl = career_bowl[career_bowl['balls_bowled'] >= 60]
            career_bowl['economy'] = (
                career_bowl['runs_conceded'] / (career_bowl['balls_bowled'] / 6)
            )
            career_bowl['bowling_sr'] = career_bowl.apply(
                lambda x: x['balls_bowled'] / x['wickets']
                if x['wickets'] > 0 else 999, axis=1
            )

            # Venue bowling stats
            venue_bowl = venue_del.groupby('bowler').agg(
                venue_wkts=('is_wicket', 'sum'),
                venue_balls=('total_runs', 'count'),
                venue_runs=('total_runs', 'sum')
            ).reset_index()
            venue_bowl['venue_economy'] = (
                venue_bowl['venue_runs'] / (venue_bowl['venue_balls'] / 6)
            )

            # Vs opposition bowling stats
            vs_bowl = vs_del.groupby('bowler').agg(
                vs_wkts=('is_wicket', 'sum'),
                vs_balls=('total_runs', 'count'),
                vs_runs=('total_runs', 'sum')
            ).reset_index()
            vs_bowl['vs_economy'] = (
                vs_bowl['vs_runs'] / (vs_bowl['vs_balls'] / 6)
            )

            # Merge all bowling stats
            bowler_scores = career_bowl.merge(
                venue_bowl[['bowler', 'venue_wkts', 'venue_economy']],
                on='bowler', how='left'
            ).merge(
                vs_bowl[['bowler', 'vs_wkts', 'vs_economy']],
                on='bowler', how='left'
            ).fillna(0)

            # Recent form
            bowler_scores['form'] = bowler_scores['bowler'].apply(
                lambda p: recent_form_bowling(p, team_del)
            )

            # Inverted economy — lower economy = better = higher score
            bowler_scores['econ_inv'] = 1 / (bowler_scores['economy'] + 0.001)
            bowler_scores['venue_econ_inv'] = 1 / (
                bowler_scores['venue_economy'] + 0.001
            )
            bowler_scores['vs_econ_inv'] = 1 / (
                bowler_scores['vs_economy'] + 0.001
            )

            # Normalise
            bowler_scores['n_wkts']  = normalise(bowler_scores['wickets'])
            bowler_scores['n_econ']  = normalise(bowler_scores['econ_inv'])
            bowler_scores['n_venue'] = normalise(bowler_scores['venue_econ_inv'])
            bowler_scores['n_vs']    = normalise(bowler_scores['vs_wkts'])
            bowler_scores['n_form']  = normalise(bowler_scores['form'])

            # Composite score
            bowler_scores['CPS'] = (
                w_bowl_wkts  * bowler_scores['n_wkts']  +
                w_bowl_econ  * bowler_scores['n_econ']  +
                w_bowl_venue * bowler_scores['n_venue'] +
                w_bowl_vs    * bowler_scores['n_vs']    +
                w_bowl_form  * bowler_scores['n_form']
            )
            bowler_scores['role'] = 'Bowler'

            # ── STEP 4: IDENTIFY ALL-ROUNDERS ──
            # Players who appear in both top batters and top bowlers
            top_bat_names  = set(
                batter_scores.nlargest(50, 'CPS')['batter']
            )
            top_bowl_names = set(
                bowler_scores.nlargest(50, 'CPS')['bowler']
            )
            allrounder_names = top_bat_names & top_bowl_names

            # ── STEP 5: BUILD TEAM XI ──
            # Get top batters (exclude all-rounders)
            top_batters_xi = batter_scores[
                ~batter_scores['batter'].isin(allrounder_names)
            ].nlargest(6, 'CPS')[['batter', 'CPS', 'average',
                                   'strike_rate', 'venue_runs', 'vs_runs']]
            top_batters_xi['role'] = 'Batter 🏏'

            # Get top bowlers (exclude all-rounders)
            top_bowlers_xi = bowler_scores[
                ~bowler_scores['bowler'].isin(allrounder_names)
            ].nlargest(4, 'CPS')[['bowler', 'CPS', 'wickets',
                                   'economy', 'venue_wkts', 'vs_wkts']]
            top_bowlers_xi['role'] = 'Bowler 🎯'

            # Get top all-rounders
            ar_bat = batter_scores[
                batter_scores['batter'].isin(allrounder_names)
            ][['batter', 'CPS']].rename(columns={'batter': 'player'})
            ar_bowl = bowler_scores[
                bowler_scores['bowler'].isin(allrounder_names)
            ][['bowler', 'CPS']].rename(columns={'bowler': 'player'})
            ar_combined = ar_bat.merge(
                ar_bowl, on='player', suffixes=('_bat', '_bowl')
            )
            ar_combined['CPS'] = (
                ar_combined['CPS_bat'] + ar_combined['CPS_bowl']
            ) / 2
            top_ar_xi = ar_combined.nlargest(2, 'CPS')[['player', 'CPS']]
            top_ar_xi['role'] = 'All-Rounder ⭐'
            top_ar_xi.rename(columns={'player': 'batter'}, inplace=True)

            # ── STEP 6: DISPLAY RESULTS ──
           # ── STEP 6: DISPLAY RESULTS ──
            st.markdown("---")
            st.markdown(
                f"## 🌟 {dt_team1}  vs  {dt_team2} "
                f"— Optimal XIs at {dt_venue}"
            )

            # Summary metrics
            m1, m2, m3, m4 = st.columns(4)
            m1.metric("Batters", len(top_batters_xi))
            m2.metric("All-Rounders", len(top_ar_xi))
            m3.metric("Bowlers", len(top_bowlers_xi))
            m4.metric("Total Players", len(top_batters_xi) +
                      len(top_ar_xi) + len(top_bowlers_xi))

            # ──  build XI for one team ──
            def build_xi(team_name):

                # Get players who have played for this team
                team_player_matches = matches[
                    (matches['team1'] == team_name) |
                    (matches['team2'] == team_name)
                ]['id'].tolist()

                team_batters = deliveries[
                    (deliveries['match_id'].isin(team_player_matches)) &
                    (deliveries['batting_team'] == team_name)
                ]['batter'].unique().tolist()

                team_bowlers = deliveries[
                    (deliveries['match_id'].isin(team_player_matches)) &
                    (deliveries['bowling_team'] == team_name)
                ]['bowler'].unique().tolist()

                # Filter scores to this team's players only
                t_bat = batter_scores[
                    batter_scores['batter'].isin(team_batters)
                ].copy()
                t_bowl = bowler_scores[
                    bowler_scores['bowler'].isin(team_bowlers)
                ].copy()

                # All-rounders for this team
                t_bat_names  = set(t_bat.nlargest(50, 'CPS')['batter'])
                t_bowl_names = set(t_bowl.nlargest(50, 'CPS')['bowler'])
                t_ar_names   = t_bat_names & t_bowl_names

                # Top batters (excl all-rounders)
                xi_bat = t_bat[
                    ~t_bat['batter'].isin(t_ar_names)
                ].nlargest(5, 'CPS')[
                    ['batter', 'CPS', 'average', 'strike_rate',
                     'venue_runs', 'vs_runs']
                ].copy()
                xi_bat['role'] = 'Batter 🏏'

                # Top bowlers (excl all-rounders)
                xi_bowl = t_bowl[
                    ~t_bowl['bowler'].isin(t_ar_names)
                ].nlargest(4, 'CPS')[
                    ['bowler', 'CPS', 'wickets', 'economy',
                     'venue_wkts', 'vs_wkts']
                ].copy()
                xi_bowl['role'] = 'Bowler 🎯'

                # Top all-rounders
                ar_b = t_bat[t_bat['batter'].isin(t_ar_names)][
                    ['batter', 'CPS']
                ].rename(columns={'batter': 'player'})
                ar_w = t_bowl[t_bowl['bowler'].isin(t_ar_names)][
                    ['bowler', 'CPS']
                ].rename(columns={'bowler': 'player'})
                ar_comb = ar_b.merge(
                    ar_w, on='player', suffixes=('_bat', '_bowl')
                )
                ar_comb['CPS'] = (
                    ar_comb['CPS_bat'] + ar_comb['CPS_bowl']
                ) / 2
                xi_ar = ar_comb.nlargest(2, 'CPS')[['player', 'CPS']].copy()
                xi_ar['role'] = 'All-Rounder ⭐'
                xi_ar.rename(columns={'player': 'batter'}, inplace=True)

                return xi_bat, xi_ar, xi_bowl

            # ── BUILD BOTH TEAMS ──
            t1_bat, t1_ar, t1_bowl = build_xi(dt_team1)
            t2_bat, t2_ar, t2_bowl = build_xi(dt_team2)

            # ── DISPLAY SIDE BY SIDE ──
            left, right = st.columns(2)

            def display_team_xi(col, team_name, xi_bat, xi_ar, xi_bowl):
                with col:
                    st.markdown(
                        f"### {team_name}"
                    )

                    # KPI row
                    c1, c2, c3 = st.columns(3)
                    c1.metric("Batters", len(xi_bat))
                    c2.metric("All-Rounders", len(xi_ar))
                    c3.metric("Bowlers", len(xi_bowl))

                    # Batting
                    st.markdown("**🏏 Batting Lineup**")
                    bat_d = xi_bat.rename(columns={
                        'batter'      : 'Player',
                        'CPS'         : 'Score',
                        'average'     : 'Avg',
                        'strike_rate' : 'SR',
                        'venue_runs'  : 'Venue Runs',
                        'vs_runs'     : 'Vs Opp',
                        'role'        : 'Role'
                    })
                    bat_d['Score'] = bat_d['Score'].round(3)
                    bat_d['Avg']   = bat_d['Avg'].round(1)
                    bat_d['SR']    = bat_d['SR'].round(1)
                    st.dataframe(
                        bat_d.set_index('Player'),
                        use_container_width=True
                    )

                    # All-rounders
                    if len(xi_ar) > 0:
                        st.markdown("**⭐ All-Rounders**")
                        ar_d = xi_ar.rename(columns={
                            'batter' : 'Player',
                            'CPS'    : 'Score',
                            'role'   : 'Role'
                        })
                        ar_d['Score'] = ar_d['Score'].round(3)
                        st.dataframe(
                            ar_d.set_index('Player'),
                            use_container_width=True
                        )

                    # Bowling
                    st.markdown("**🎯 Bowling Attack**")
                    bowl_d = xi_bowl.rename(columns={
                        'bowler'    : 'Player',
                        'CPS'       : 'Score',
                        'wickets'   : 'Wkts',
                        'economy'   : 'Econ',
                        'venue_wkts': 'Venue Wkts',
                        'vs_wkts'   : 'Vs Opp',
                        'role'      : 'Role'
                    })
                    bowl_d['Score'] = bowl_d['Score'].round(3)
                    bowl_d['Econ']  = bowl_d['Econ'].round(2)
                    st.dataframe(
                        bowl_d.set_index('Player'),
                        use_container_width=True
                    )

                    # CPS chart
                    all_p = pd.concat([
                        xi_bat[['batter', 'CPS', 'role']].rename(
                            columns={'batter': 'player'}
                        ),
                        xi_ar[['batter', 'CPS', 'role']].rename(
                            columns={'batter': 'player'}
                        ),
                        xi_bowl[['bowler', 'CPS', 'role']].rename(
                            columns={'bowler': 'player'}
                        )
                    ])
                    color_map = {
                        'Batter 🏏'      : '#3498db',
                        'All-Rounder ⭐' : '#f39c12',
                        'Bowler 🎯'      : '#e74c3c'
                    }
                    fig = px.bar(
                        all_p.sort_values('CPS', ascending=True),
                        x='CPS', y='player', color='role',
                        orientation='h',
                        color_discrete_map=color_map,
                        title=f'CPS — {team_name}',
                        labels={'CPS': 'Score', 'player': ''},
                        text='CPS'
                    )
                    fig.update_traces(
                        texttemplate='%{text:.3f}',
                        textposition='outside'
                    )
                    fig.update_layout(
                        height=450, plot_bgcolor='white',
                        showlegend=True
                    )
                    st.plotly_chart(fig, use_container_width=True)

            # Render both teams
            display_team_xi(left,  dt_team1, t1_bat, t1_ar, t1_bowl)
            display_team_xi(right, dt_team2, t2_bat, t2_ar, t2_bowl)

            # ── SCORING EXPLANATION ──
            st.markdown("---")
            st.info(
                "**How Composite Performance Score (CPS) works:** "
                "Combines 5 factors — career batting average / strike rate "
                "(or wickets / economy for bowlers), venue-specific performance, "
                "head-to-head record vs the opposition, and recent form using "
                "exponential decay weighting so recent seasons count more. "
                "All components normalised to 0–1 before combining."
            )




# ═════════════════════════════════════════════
# TAB 3 — HYPOTHESIS TESTING
# ═════════════════════════════════════════════
# ═════════════════════════════════════════════
# TAB 3 — HYPOTHESIS TESTING
# ═════════════════════════════════════════════
with tab3:

    st.markdown("### 🔬 Statistical Hypothesis Testing Lab")
    st.markdown(
        "Each test uses one of two methods — **Chi-Square** for categorical "
        "questions and **Pearson Correlation** for numeric questions. "
        "Select a hypothesis, choose your confidence level, and run the test."
    )

    # ── METHOD EXPLAINER ──
    with st.expander("📖 Understanding the Two Methods Used"):
        ec1, ec2 = st.columns(2)
        with ec1:
            st.markdown("""
            #### Chi-Square Test
            **Used when:** Both variables are categories (text/groups)

            **What it asks:** Are these two things independent of each other,
            or does one influence the other?

            **Example:** Does winning the toss affect whether you win the match?
            - We compare what **actually happened** vs what we'd **expect
            if there was no relationship**
            - If the gap is large → small p-value → they ARE related
            - If the gap is small → large p-value → they are independent

            **Key output:** Chi² statistic + p-value
            """)
        with ec2:
            st.markdown("""
            #### Pearson Correlation
            **Used when:** Both variables are numbers

            **What it measures:** How strongly do two numbers move together?

            **The r value:**
            - r close to +1 → strong positive relationship
            - r close to 0  → no relationship
            - r close to -1 → strong negative relationship

            **Example:** As season year increases, do scores increase too?
            - r = +0.7 means strong upward trend
            - p-value tells us if this trend is real or just chance

            **Key output:** r (correlation) + p-value
            """)

    st.markdown("---")

    # ── TEST SELECTOR ──
    test_options = {
        "1. Does winning the toss affect match outcome?"         : "toss_chi",
        "2. Does toss decision (bat/field) vary by venue?"       : "toss_venue_chi",
        "3. Has average scoring increased over the seasons?"     : "scoring_trend",
        "4. Do higher scores lead to larger winning margins?"    : "score_margin_corr",
        "5. Does winning margin correlate with powerplay score?" : "powerplay_margin",
    }

    selected_test = st.selectbox(
        "Choose a hypothesis to test:",
        list(test_options.keys())
    )
    test_key = test_options[selected_test]

    confidence = st.radio(
        "Confidence Level:",
        ["90% (α = 0.10)", "95% (α = 0.05)", "99% (α = 0.01)"],
        index=1, horizontal=True
    )
    alpha_map = {
        "90% (α = 0.10)": 0.10,
        "95% (α = 0.05)": 0.05,
        "99% (α = 0.01)": 0.01
    }
    alpha = alpha_map[confidence]

    run_test = st.button("▶️ Run Test", type="primary")

    if run_test:
        st.markdown("---")

        # ── HELPER: verdict display ──
        def show_verdict(p_value, alpha, null_hyp, alt_hyp,
                         test_name, stat_name, stat_value):
            reject = p_value < alpha

            st.markdown("#### 📋 Test Result")
            r1, r2, r3 = st.columns(3)
            r1.metric("Method Used", test_name)
            r2.metric(stat_name, f"{stat_value:.4f}")
            r3.metric("P-Value", f"{p_value:.4f}")

            st.markdown("#### 🧪 Hypotheses")
            hc1, hc2 = st.columns(2)
            with hc1:
                st.info(f"**H₀ (Null):**\n{null_hyp}")
            with hc2:
                st.info(f"**H₁ (Alternative):**\n{alt_hyp}")

            st.markdown("#### ✅ Verdict")
            if reject:
                st.success(
                    f"**Reject the Null Hypothesis** ✅ — "
                    f"p-value ({p_value:.4f}) < α ({alpha}). "
                    f"At {int((1-alpha)*100)}% confidence, the effect "
                    f"IS statistically significant."
                )
            else:
                st.warning(
                    f"**Fail to Reject the Null Hypothesis** ⚠️ — "
                    f"p-value ({p_value:.4f}) ≥ α ({alpha}). "
                    f"Not enough evidence of a statistically significant effect."
                )
            return reject

        # ════════════════════════════════
        # TEST 1 — TOSS VS MATCH OUTCOME
        # ════════════════════════════════
        if test_key == "toss_chi":
            matches_valid['toss_won'] = (
                matches_valid['toss_winner'] == matches_valid['winner']
            ).map({True: 'Won Match', False: 'Lost Match'})

            ct = pd.crosstab(
                matches_valid['toss_decision'],
                matches_valid['toss_won']
            )
            chi2, p, dof, _ = stats.chi2_contingency(ct)

            reject = show_verdict(
                p, alpha,
                "Toss outcome has no effect on match result.",
                "Toss outcome significantly affects match result.",
                "Chi-Square", "Chi² Statistic", chi2
            )

            st.markdown("#### 💡 Plain English Interpretation")
            if reject:
                st.write(
                    "The data suggests toss does play a measurable role. "
                    "The decision to bat or field after winning the toss "
                    "appears to influence match results in a statistically "
                    "meaningful way at this confidence level."
                )
            else:
                st.write(
                    "Despite popular belief that the toss is a major advantage, "
                    "the data does not support this. Toss winners win roughly "
                    "as often as they lose — match outcomes are driven more "
                    "by team quality and performance than by the toss coin."
                )

            toss_viz = matches_valid.groupby(
                ['toss_decision', 'toss_won']
            ).size().reset_index(name='count')

            fig = px.bar(
                toss_viz, x='toss_decision', y='count',
                color='toss_won', barmode='group',
                color_discrete_map={
                    'Won Match' : '#27ae60',
                    'Lost Match': '#e74c3c'
                },
                title='Match Outcomes by Toss Decision',
                labels={
                    'toss_decision': 'Toss Decision',
                    'count'        : 'Matches',
                    'toss_won'     : 'Outcome'
                },
                text='count'
            )
            fig.update_traces(textposition='outside')
            fig.update_layout(height=420, plot_bgcolor='white')
            st.plotly_chart(fig, use_container_width=True)

        # ════════════════════════════════
        # TEST 2 — TOSS DECISION BY VENUE
        # ════════════════════════════════
        elif test_key == "toss_venue_chi":
            top_venues = matches_valid['venue'].value_counts()\
                                               .head(8).index.tolist()
            venue_toss = matches_valid[
                matches_valid['venue'].isin(top_venues)
            ]
            ct = pd.crosstab(
                venue_toss['venue'],
                venue_toss['toss_decision']
            )
            chi2, p, dof, _ = stats.chi2_contingency(ct)

            reject = show_verdict(
                p, alpha,
                "Toss decision does not vary significantly across venues.",
                "Toss decision varies significantly across venues — "
                "captains adapt strategy based on ground conditions.",
                "Chi-Square", "Chi² Statistic", chi2
            )

            st.markdown("#### 💡 Plain English Interpretation")
            if reject:
                st.write(
                    "Captains make different toss decisions at different "
                    "venues — pitch conditions, dew factor, boundary size, "
                    "and ground history measurably influence whether a "
                    "captain chooses to bat or bowl first. This is "
                    "statistically confirmed data-backed tactical thinking."
                )
            else:
                st.write(
                    "Captains appear to apply a broadly consistent toss "
                    "strategy regardless of venue, or the variation across "
                    "grounds is not large enough to be statistically confirmed."
                )

            ct_pct = ct.div(ct.sum(axis=1), axis=0) * 100
            ct_reset = ct_pct.reset_index().melt(
                id_vars='venue',
                var_name='decision',
                value_name='percentage'
            )
            ct_reset['venue'] = ct_reset['venue'].apply(
                lambda x: x[:30] + '...' if len(x) > 30 else x
            )
            fig = px.bar(
                ct_reset, x='percentage', y='venue',
                color='decision', orientation='h',
                barmode='stack',
                color_discrete_sequence=['#3498db', '#e74c3c'],
                title='Toss Decision % by Venue (Top 8)',
                labels={
                    'percentage': 'Percentage (%)',
                    'venue'     : '',
                    'decision'  : 'Decision'
                },
                text='percentage'
            )
            fig.update_traces(texttemplate='%{text:.1f}%',
                              textposition='inside')
            fig.update_layout(height=420, plot_bgcolor='white')
            st.plotly_chart(fig, use_container_width=True)

        # ════════════════════════════════
        # TEST 3 — SCORING TREND
        # ════════════════════════════════
        elif test_key == "scoring_trend":
            del_season = deliveries.merge(
                matches[['id', 'season']], left_on='match_id', right_on='id'
            )
            fi = del_season[del_season['inning'] == 1]
            season_avg = fi.groupby(
                ['season', 'match_id']
            )['total_runs'].sum().reset_index()\
             .groupby('season')['total_runs'].mean().reset_index()

            corr, p = stats.pearsonr(
                season_avg['season'],
                season_avg['total_runs']
            )

            reject = show_verdict(
                p, alpha,
                "There is no significant correlation between season "
                "year and average first innings score.",
                "Average scores have significantly increased over the years.",
                "Pearson Correlation", "r (Correlation)", corr
            )

            st.markdown("#### 💡 Plain English Interpretation")
            if reject:
                st.write(
                    f"r = {corr:.3f} — a strong positive correlation. "
                    f"Average first innings scores rose from "
                    f"{season_avg['total_runs'].iloc[0]:.0f} in "
                    f"{int(season_avg['season'].iloc[0])} to "
                    f"{season_avg['total_runs'].iloc[-1]:.0f} in "
                    f"{int(season_avg['season'].iloc[-1])}. "
                    f"The p-value confirms this trend is statistically "
                    f"real — not a chance fluctuation. T20 batting has "
                    f"genuinely evolved toward more aggressive play over "
                    f"16 seasons."
                )
            else:
                st.write(
                    "Despite a visible upward trend, season-to-season "
                    "variation is high enough that we cannot statistically "
                    "confirm a consistent scoring increase at this "
                    "confidence level."
                )

            fig = px.scatter(
                season_avg, x='season', y='total_runs',
                trendline='ols',
                trendline_color_override='#e74c3c',
                title=f'Avg 1st Innings Score by Season '
                      f'(r = {corr:.3f}, p = {p:.4f})',
                labels={
                    'season'    : 'Season',
                    'total_runs': 'Avg Score'
                },
                color_discrete_sequence=['#3498db'],
                text='season'
            )
            fig.update_traces(
                marker=dict(size=10),
                selector=dict(mode='markers')
            )
            fig.update_layout(height=420, plot_bgcolor='white')
            st.plotly_chart(fig, use_container_width=True)

        # ════════════════════════════════
        # TEST 4 — SCORE VS WINNING MARGIN
        # ════════════════════════════════
        elif test_key == "score_margin_corr":
            run_wins = matches_valid[
                matches_valid['result'] == 'runs'
            ].copy()

            win_scores = deliveries.merge(
                run_wins[['id', 'winner']],
                left_on='match_id', right_on='id'
            )
            win_scores = win_scores[
                win_scores['batting_team'] == win_scores['winner']
            ].groupby('match_id')['total_runs'].sum().reset_index()
            win_scores.columns = ['id', 'winner_score']

            merged = run_wins.merge(win_scores, on='id')
            corr, p = stats.pearsonr(
                merged['winner_score'],
                merged['result_margin']
            )

            reject = show_verdict(
                p, alpha,
                "Winning team's score has no significant correlation "
                "with winning margin.",
                "Higher scores significantly correlate with "
                "larger winning margins.",
                "Pearson Correlation", "r (Correlation)", corr
            )

            st.markdown("#### 💡 Plain English Interpretation")
            if reject:
                st.write(
                    f"r = {corr:.3f} confirms teams posting bigger scores "
                    f"tend to win by larger margins. Every extra run adds "
                    f"mathematical and psychological pressure on the chasing "
                    f"team — this data confirms that posting a big total "
                    f"is a genuine strategic advantage in T20 cricket."
                )
            else:
                st.write(
                    "Winning score and winning margin do not show a "
                    "statistically significant correlation — even modest "
                    "totals can produce large margins when bowling sides "
                    "dominate completely."
                )

            fig = px.scatter(
                merged,
                x='winner_score', y='result_margin',
                trendline='ols',
                trendline_color_override='#e74c3c',
                opacity=0.5,
                title=f'Winner Score vs Winning Margin '
                      f'(r = {corr:.3f}, p = {p:.4f})',
                labels={
                    'winner_score'  : 'Winning Team Score',
                    'result_margin' : 'Winning Margin (Runs)'
                },
                color_discrete_sequence=['#3498db']
            )
            fig.update_layout(height=420, plot_bgcolor='white')
            st.plotly_chart(fig, use_container_width=True)

        # ════════════════════════════════
        # TEST 5 — POWERPLAY SCORE VS WINNING MARGIN
        # ════════════════════════════════
        elif test_key == "powerplay_margin":
            run_wins = matches_valid[
                matches_valid['result'] == 'runs'
            ].copy()

            # Powerplay score for winning team in 1st innings
            pp_scores = deliveries.merge(
                run_wins[['id', 'winner']],
                left_on='match_id', right_on='id'
            )
            pp_scores = pp_scores[
                (pp_scores['batting_team'] == pp_scores['winner']) &
                (pp_scores['inning'] == 1) &
                (pp_scores['over'] <= 5)
            ].groupby('match_id')['total_runs'].sum().reset_index()
            pp_scores.columns = ['id', 'pp_score']

            merged_pp = run_wins.merge(pp_scores, on='id')
            corr, p = stats.pearsonr(
                merged_pp['pp_score'],
                merged_pp['result_margin']
            )

            reject = show_verdict(
                p, alpha,
                "Powerplay score has no significant correlation "
                "with winning margin.",
                "A strong powerplay score significantly correlates "
                "with a larger winning margin.",
                "Pearson Correlation", "r (Correlation)", corr
            )

            st.markdown("#### 💡 Plain English Interpretation")
            if reject:
                st.write(
                    f"r = {corr:.3f} — powerplay performance measurably "
                    f"impacts final winning margins. Teams that dominate "
                    f"the first 6 overs build momentum that statistically "
                    f"translates into larger wins. This validates the "
                    f"strategic importance of a strong powerplay in T20 cricket."
                )
            else:
                st.write(
                    "Powerplay score alone does not significantly predict "
                    "winning margin — suggesting middle-over and death-over "
                    "performance play an equally important role in "
                    "determining the final result."
                )

            fig = px.scatter(
                merged_pp,
                x='pp_score', y='result_margin',
                trendline='ols',
                trendline_color_override='#e74c3c',
                opacity=0.5,
                title=f'Powerplay Score vs Winning Margin '
                      f'(r = {corr:.3f}, p = {p:.4f})',
                labels={
                    'pp_score'      : 'Powerplay Score (Overs 1–6)',
                    'result_margin' : 'Winning Margin (Runs)'
                },
                color_discrete_sequence=['#3498db']
            )
            fig.update_layout(height=420, plot_bgcolor='white')
            st.plotly_chart(fig, use_container_width=True)

        # ── P-VALUE EXPLAINER ──
        st.markdown("---")
        with st.expander("📖 How to read the p-value"):
            st.markdown("""
            **P-value in plain English:**

            The p-value is the probability that your result happened purely
            by chance — assuming there is actually no real effect.

            | P-value | Meaning |
            |---|---|
            | p < 0.01 | Very strong evidence — less than 1% chance it's random |
            | p < 0.05 | Strong evidence — less than 5% chance it's random |
            | p < 0.10 | Moderate evidence — less than 10% chance it's random |
            | p ≥ 0.10 | Weak evidence — could easily be random |

            **Remember:**
            - Rejecting H₀ does NOT prove the alternative is true — it means
            the data gives strong enough evidence to doubt the null
            - Failing to reject H₀ does NOT mean nothing is happening —
            it means the data isn't strong enough to confirm something is

            **α (alpha)** is your threshold — the maximum p-value you're
            willing to accept as "good enough evidence."
            At 95% confidence, α = 0.05.
            """)




# ═════════════════════════════════════════════
# TAB 4 — PLAYER ANALYZER
# ═════════════════════════════════════════════
with tab4:

    st.markdown("### 👤 Player Analyzer")
    st.markdown(
        "Search any player — get their complete career stats, "
        "season-wise form curve, consistency score, venue performance, "
        "and head-to-head record against every opposition."
    )
    st.markdown("---")

    # ── PLAYER TYPE SELECTOR ──
    player_type = st.radio(
        "Analyze as:",
        ["🏏 Batter", "🎯 Bowler"],
        horizontal=True
    )
    is_batter = player_type == "🏏 Batter"

    # ── PLAYER SEARCH ──
    if is_batter:
        all_players = sorted(deliveries['batter'].unique().tolist())
    else:
        all_players = sorted(deliveries['bowler'].unique().tolist())

    selected_player = st.selectbox(
        "Search Player:",
        all_players,
        index=all_players.index('V Kohli')
        if 'V Kohli' in all_players
        else 0
    )

    analyze_btn = st.button("🔍 Analyze Player", type="primary")

    if analyze_btn:
        with st.spinner(f"Analyzing {selected_player}..."):

            # ── MERGE DELIVERIES WITH SEASON ──
            del_season = deliveries.merge(
                matches[['id', 'season', 'venue']],
                left_on='match_id', right_on='id'
            )

            # ════════════════════════════════
            # BATTER ANALYSIS
            # ════════════════════════════════
            if is_batter:
                p_del = del_season[
                    del_season['batter'] == selected_player
                ].copy()

                if len(p_del) == 0:
                    st.error(f"No batting data found for {selected_player}")
                    st.stop()

                # ── CAREER STATS ──
                total_runs   = p_del['batsman_runs'].sum()
                total_balls  = len(p_del)
                total_inn    = p_del['match_id'].nunique()
                strike_rate  = total_runs / total_balls * 100
                avg          = total_runs / total_inn
                total_fours  = (p_del['batsman_runs'] == 4).sum()
                total_sixes  = (p_del['batsman_runs'] == 6).sum()
                seasons_play = p_del['season'].nunique()
                highest      = p_del.groupby('match_id')[
                    'batsman_runs'
                ].sum().max()

                # Consistency score
                match_scores = p_del.groupby('match_id')[
                    'batsman_runs'
                ].sum()
                consistency  = (
                    match_scores.std() / match_scores.mean() * 100
                ) if match_scores.mean() > 0 else 0
                consist_label = (
                    "Very Consistent 🟢" if consistency < 80
                    else "Moderate 🟡" if consistency < 120
                    else "Inconsistent 🔴"
                )

                st.markdown(f"## 🏏 {selected_player} — Batting Profile")
                st.markdown("---")

                # ── KPI CARDS ROW 1 ──
                st.markdown("### 📊 Career Overview")
                c1, c2, c3, c4, c5, c6 = st.columns(6)
                c1.metric("Total Runs",    f"{total_runs:,}")
                c2.metric("Innings",       f"{total_inn:,}")
                c3.metric("Batting Avg",   f"{avg:.1f}")
                c4.metric("Strike Rate",   f"{strike_rate:.1f}")
                c5.metric("Seasons",       f"{seasons_play}")
                c6.metric("Highest Score", f"{int(highest)}")

                c7, c8, c9, _, _, _ = st.columns(6)
                c7.metric("Total Fours",   f"{total_fours:,}")
                c8.metric("Total Sixes",   f"{total_sixes:,}")
                c9.metric("Consistency",   consist_label)

                st.markdown("---")

                # ── ROW 1: SEASON TREND + ROLLING FORM ──
                st.markdown("### 📈 Form & Trend Analysis")
                r1c1, r1c2 = st.columns(2)

                with r1c1:
                    season_runs = p_del.groupby(
                        ['season', 'match_id']
                    )['batsman_runs'].sum().reset_index()
                    season_avg_runs = season_runs.groupby(
                        'season'
                    )['batsman_runs'].mean().reset_index()
                    season_avg_runs.columns = ['season', 'avg_runs']

                    fig_season = px.bar(
                        season_avg_runs, x='season', y='avg_runs',
                        title=f'{selected_player} — Avg Runs per Season',
                        labels={
                            'season'  : 'Season',
                            'avg_runs': 'Avg Runs per Match'
                        },
                        color='avg_runs',
                        color_continuous_scale='Blues',
                        text='avg_runs'
                    )
                    fig_season.update_traces(
                        texttemplate='%{text:.0f}',
                        textposition='outside'
                    )
                    fig_season.update_layout(
                        height=380, plot_bgcolor='white',
                        showlegend=False,
                        coloraxis_showscale=False
                    )
                    st.plotly_chart(fig_season, use_container_width=True)

                with r1c2:
                    # Rolling 10-innings form
                    innings_scores = p_del.groupby(
                        'match_id'
                    )['batsman_runs'].sum().reset_index()
                    innings_scores.columns = ['match_id', 'runs']
                    innings_scores['innings_no'] = range(
                        1, len(innings_scores) + 1
                    )
                    innings_scores['rolling_avg'] = innings_scores[
                        'runs'
                    ].rolling(window=10, min_periods=3).mean()

                    fig_roll = go.Figure()
                    fig_roll.add_trace(go.Bar(
                        x=innings_scores['innings_no'],
                        y=innings_scores['runs'],
                        name='Innings Score',
                        marker_color='#bdc3c7',
                        opacity=0.6
                    ))
                    fig_roll.add_trace(go.Scatter(
                        x=innings_scores['innings_no'],
                        y=innings_scores['rolling_avg'],
                        name='10-Innings Rolling Avg',
                        line=dict(color='#e74c3c', width=2.5),
                        mode='lines'
                    ))
                    fig_roll.update_layout(
                        title=f'{selected_player} — Form Curve '
                              f'(10-Innings Rolling Avg)',
                        xaxis_title='Innings Number',
                        yaxis_title='Runs',
                        height=380,
                        plot_bgcolor='white',
                        legend=dict(
                            orientation='h',
                            yanchor='bottom', y=1.02
                        )
                    )
                    st.plotly_chart(fig_roll, use_container_width=True)

                st.markdown("---")

                # ── ROW 2: VENUE + OPPOSITION ──
                st.markdown("### 🏟️ Venue & Opposition Analysis")
                r2c1, r2c2 = st.columns(2)

                with r2c1:
                    venue_runs = p_del.groupby('venue').agg(
                        runs=('batsman_runs', 'sum'),
                        innings=('match_id', 'nunique')
                    ).reset_index()
                    venue_runs['avg'] = (
                        venue_runs['runs'] / venue_runs['innings']
                    )
                    venue_runs = venue_runs[
                        venue_runs['innings'] >= 2
                    ].sort_values('avg', ascending=False)

                    venue_runs['venue_short'] = venue_runs['venue'].apply(
                        lambda x: x[:25] + '...' if len(x) > 25 else x
                    )

                    top5  = venue_runs.head(5).copy()
                    top5['label'] = 'Best 🟢'
                    bot5  = venue_runs.tail(5).copy()
                    bot5['label'] = 'Worst 🔴'
                    venue_chart = pd.concat([top5, bot5])

                    fig_venue = px.bar(
                        venue_chart,
                        x='avg', y='venue_short',
                        color='label',
                        orientation='h',
                        color_discrete_map={
                            'Best 🟢' : '#27ae60',
                            'Worst 🔴': '#e74c3c'
                        },
                        title=f'Best & Worst Venues (Avg Runs)',
                        labels={
                            'avg'        : 'Avg Runs',
                            'venue_short': '',
                            'label'      : ''
                        },
                        text='avg'
                    )
                    fig_venue.update_traces(
                        texttemplate='%{text:.1f}',
                        textposition='outside'
                    )
                    fig_venue.update_layout(
                        height=420, plot_bgcolor='white'
                    )
                    st.plotly_chart(fig_venue, use_container_width=True)

                with r2c2:
                    opp_runs = p_del.groupby('bowling_team').agg(
                        runs=('batsman_runs', 'sum'),
                        innings=('match_id', 'nunique')
                    ).reset_index()
                    opp_runs['avg'] = (
                        opp_runs['runs'] / opp_runs['innings']
                    )
                    opp_runs = opp_runs[
                        opp_runs['innings'] >= 2
                    ].sort_values('avg', ascending=True)

                    fig_opp = px.bar(
                        opp_runs,
                        x='avg', y='bowling_team',
                        orientation='h',
                        color='avg',
                        color_continuous_scale='RdYlGn',
                        title=f'Avg Runs vs Each Team',
                        labels={
                            'avg'         : 'Avg Runs',
                            'bowling_team': ''
                        },
                        text='avg'
                    )
                    fig_opp.update_traces(
                        texttemplate='%{text:.1f}',
                        textposition='outside'
                    )
                    fig_opp.update_layout(
                        height=420, plot_bgcolor='white',
                        coloraxis_showscale=False
                    )
                    st.plotly_chart(fig_opp, use_container_width=True)

                st.markdown("---")

                # ── ROW 3: PHASE ANALYSIS + DISMISSAL TYPES ──
                st.markdown("### ⚡ Phase & Dismissal Analysis")
                r3c1, r3c2 = st.columns(2)

                with r3c1:
                    phase_stats = p_del.groupby('phase').agg(
                        runs=('batsman_runs', 'sum'),
                        balls=('batsman_runs', 'count')
                    ).reset_index()
                    phase_stats['sr'] = (
                        phase_stats['runs'] /
                        phase_stats['balls'] * 100
                    )
                    phase_stats = phase_stats.reindex(
                        phase_stats['phase'].map({
                            'Powerplay (1–6)' : 0,
                            'Middle (7–15)'   : 1,
                            'Death (16–20)'   : 2
                        }).sort_values().index
                    )

                    fig_phase = px.bar(
                        phase_stats, x='phase', y='sr',
                        color='phase',
                        color_discrete_sequence=[
                            '#2ecc71', '#3498db', '#e74c3c'
                        ],
                        title=f'Strike Rate by Match Phase',
                        labels={
                            'phase': 'Phase',
                            'sr'   : 'Strike Rate'
                        },
                        text='sr'
                    )
                    fig_phase.update_traces(
                        texttemplate='%{text:.1f}',
                        textposition='outside'
                    )
                    fig_phase.update_layout(
                        height=350, plot_bgcolor='white',
                        showlegend=False
                    )
                    st.plotly_chart(fig_phase, use_container_width=True)

                with r3c2:
                    dismissals = p_del[
                        p_del['player_dismissed'] == selected_player
                    ]['dismissal_kind'].value_counts().reset_index()
                    dismissals.columns = ['dismissal_type', 'count']

                    if len(dismissals) > 0:
                        fig_dis = px.pie(
                            dismissals,
                            values='count',
                            names='dismissal_type',
                            hole=0.45,
                            title=f'How Does {selected_player} Get Out?',
                            color_discrete_sequence=px.colors.qualitative.Set2
                        )
                        fig_dis.update_layout(height=350)
                        st.plotly_chart(fig_dis, use_container_width=True)
                    else:
                        st.info("No dismissal data available.")

            # ════════════════════════════════
            # BOWLER ANALYSIS
            # ════════════════════════════════
            else:
                p_del = del_season[
                    del_season['bowler'] == selected_player
                ].copy()

                valid_wkts = p_del[
                    (p_del['is_wicket'] == 1) &
                    (~p_del['dismissal_kind'].isin(
                        ['run out', 'retired hurt',
                         'obstructing the field']
                    ))
                ]

                if len(p_del) == 0:
                    st.error(
                        f"No bowling data found for {selected_player}"
                    )
                    st.stop()

                # ── CAREER STATS ──
                total_wkts   = len(valid_wkts)
                total_balls  = len(p_del)
                total_runs   = p_del['total_runs'].sum()
                total_overs  = total_balls / 6
                economy      = total_runs / total_overs
                bowling_avg  = (
                    total_runs / total_wkts if total_wkts > 0 else 0
                )
                bowling_sr   = (
                    total_balls / total_wkts if total_wkts > 0 else 0
                )
                seasons_play = p_del['season'].nunique()
                best_match   = valid_wkts.groupby(
                    'match_id'
                ).size().max() if total_wkts > 0 else 0

                # Consistency
                match_wkts   = valid_wkts.groupby('match_id').size()
                consistency  = (
                    match_wkts.std() / match_wkts.mean() * 100
                ) if len(match_wkts) > 0 and match_wkts.mean() > 0 else 0
                consist_label = (
                    "Very Consistent 🟢" if consistency < 80
                    else "Moderate 🟡" if consistency < 120
                    else "Inconsistent 🔴"
                )

                st.markdown(f"## 🎯 {selected_player} — Bowling Profile")
                st.markdown("---")

                # ── KPI CARDS ──
                st.markdown("### 📊 Career Overview")
                c1, c2, c3, c4, c5, c6 = st.columns(6)
                c1.metric("Total Wickets", f"{total_wkts:,}")
                c2.metric("Economy Rate", f"{economy:.2f}")
                c3.metric("Bowling Avg",  f"{bowling_avg:.1f}")
                c4.metric("Strike Rate",  f"{bowling_sr:.1f}")
                c5.metric("Seasons",      f"{seasons_play}")
                c6.metric("Best Figures", f"{int(best_match)}-fer")

                _, c8, _, _, _, _ = st.columns(6)
                c8.metric("Consistency", consist_label)

                st.markdown("---")

                # ── ROW 1: SEASON WICKETS + ROLLING FORM ──
                st.markdown("### 📈 Form & Trend Analysis")
                r1c1, r1c2 = st.columns(2)

                with r1c1:
                    season_wkts = valid_wkts.groupby(
                        'season'
                    ).size().reset_index(name='wickets')

                    fig_sw = px.bar(
                        season_wkts, x='season', y='wickets',
                        title=f'{selected_player} — Wickets per Season',
                        labels={
                            'season' : 'Season',
                            'wickets': 'Wickets'
                        },
                        color='wickets',
                        color_continuous_scale='Reds',
                        text='wickets'
                    )
                    fig_sw.update_traces(
                        texttemplate='%{text}',
                        textposition='outside'
                    )
                    fig_sw.update_layout(
                        height=380, plot_bgcolor='white',
                        showlegend=False,
                        coloraxis_showscale=False
                    )
                    st.plotly_chart(fig_sw, use_container_width=True)

                with r1c2:
                    match_wkts_series = valid_wkts.groupby(
                        'match_id'
                    ).size().reset_index(name='wickets')
                    match_wkts_series['match_no'] = range(
                        1, len(match_wkts_series) + 1
                    )
                    match_wkts_series['rolling_avg'] = match_wkts_series[
                        'wickets'
                    ].rolling(window=10, min_periods=3).mean()

                    fig_roll = go.Figure()
                    fig_roll.add_trace(go.Bar(
                        x=match_wkts_series['match_no'],
                        y=match_wkts_series['wickets'],
                        name='Match Wickets',
                        marker_color='#bdc3c7',
                        opacity=0.6
                    ))
                    fig_roll.add_trace(go.Scatter(
                        x=match_wkts_series['match_no'],
                        y=match_wkts_series['rolling_avg'],
                        name='10-Match Rolling Avg',
                        line=dict(color='#e74c3c', width=2.5),
                        mode='lines'
                    ))
                    fig_roll.update_layout(
                        title=f'{selected_player} — Form Curve '
                              f'(10-Match Rolling Avg)',
                        xaxis_title='Match Number',
                        yaxis_title='Wickets',
                        height=380,
                        plot_bgcolor='white',
                        legend=dict(
                            orientation='h',
                            yanchor='bottom', y=1.02
                        )
                    )
                    st.plotly_chart(fig_roll, use_container_width=True)

                st.markdown("---")

                # ── ROW 2: VENUE + OPPOSITION ──
                st.markdown("### 🏟️ Venue & Opposition Analysis")
                r2c1, r2c2 = st.columns(2)

                with r2c1:
                    venue_wkts = valid_wkts.groupby('venue').agg(
                        wickets=('match_id', 'count'),
                        matches=('match_id', 'nunique')
                    ).reset_index()
                    venue_wkts['wkts_per_match'] = (
                        venue_wkts['wickets'] /
                        venue_wkts['matches']
                    )
                    venue_wkts = venue_wkts[
                        venue_wkts['matches'] >= 2
                    ].sort_values('wkts_per_match', ascending=False)

                    venue_wkts['venue_short'] = venue_wkts['venue'].apply(
                        lambda x: x[:25] + '...' if len(x) > 25 else x
                    )

                    top5v  = venue_wkts.head(5).copy()
                    top5v['label'] = 'Best 🟢'
                    bot5v  = venue_wkts.tail(5).copy()
                    bot5v['label'] = 'Worst 🔴'
                    venue_chart = pd.concat([top5v, bot5v])

                    fig_vw = px.bar(
                        venue_chart,
                        x='wkts_per_match',
                        y='venue_short',
                        color='label',
                        orientation='h',
                        color_discrete_map={
                            'Best 🟢' : '#27ae60',
                            'Worst 🔴': '#e74c3c'
                        },
                        title='Best & Worst Venues (Wickets/Match)',
                        labels={
                            'wkts_per_match': 'Wickets per Match',
                            'venue_short'   : '',
                            'label'         : ''
                        },
                        text='wkts_per_match'
                    )
                    fig_vw.update_traces(
                        texttemplate='%{text:.2f}',
                        textposition='outside'
                    )
                    fig_vw.update_layout(
                        height=420, plot_bgcolor='white'
                    )
                    st.plotly_chart(fig_vw, use_container_width=True)

                with r2c2:
                    opp_wkts = valid_wkts.groupby(
                        'batting_team'
                    ).size().reset_index(name='wickets')
                    opp_wkts = opp_wkts.sort_values(
                        'wickets', ascending=True
                    )

                    fig_ow = px.bar(
                        opp_wkts,
                        x='wickets', y='batting_team',
                        orientation='h',
                        color='wickets',
                        color_continuous_scale='RdYlGn',
                        title='Wickets vs Each Team',
                        labels={
                            'wickets'     : 'Wickets',
                            'batting_team': ''
                        },
                        text='wickets'
                    )
                    fig_ow.update_traces(
                        texttemplate='%{text}',
                        textposition='outside'
                    )
                    fig_ow.update_layout(
                        height=420, plot_bgcolor='white',
                        coloraxis_showscale=False
                    )
                    st.plotly_chart(fig_ow, use_container_width=True)

                st.markdown("---")

                # ── ROW 3: PHASE ECONOMY + DISMISSAL TYPES ──
                st.markdown("### ⚡ Phase & Dismissal Analysis")
                r3c1, r3c2 = st.columns(2)

                with r3c1:
                    phase_bowl = p_del.groupby('phase').agg(
                        runs=('total_runs', 'sum'),
                        balls=('total_runs', 'count')
                    ).reset_index()
                    phase_bowl['economy'] = (
                        phase_bowl['runs'] /
                        (phase_bowl['balls'] / 6)
                    )

                    fig_pe = px.bar(
                        phase_bowl, x='phase', y='economy',
                        color='phase',
                        color_discrete_sequence=[
                            '#2ecc71', '#3498db', '#e74c3c'
                        ],
                        title='Economy Rate by Match Phase',
                        labels={
                            'phase'  : 'Phase',
                            'economy': 'Economy Rate'
                        },
                        text='economy'
                    )
                    fig_pe.update_traces(
                        texttemplate='%{text:.2f}',
                        textposition='outside'
                    )
                    fig_pe.update_layout(
                        height=350, plot_bgcolor='white',
                        showlegend=False
                    )
                    st.plotly_chart(fig_pe, use_container_width=True)

                with r3c2:
                    dis_types = valid_wkts[
                        'dismissal_kind'
                    ].value_counts().reset_index()
                    dis_types.columns = ['dismissal_type', 'count']

                    if len(dis_types) > 0:
                        fig_dt = px.pie(
                            dis_types,
                            values='count',
                            names='dismissal_type',
                            hole=0.45,
                            title=f'How Does {selected_player} Take Wickets?',
                            color_discrete_sequence=px.colors.qualitative.Set2
                        )
                        fig_dt.update_layout(height=350)
                        st.plotly_chart(fig_dt, use_container_width=True)
                    else:
                        st.info("No dismissal data available.")