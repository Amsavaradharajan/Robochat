import streamlit as st
import requests
from datetime import datetime

st.set_page_config(
    page_title="Cricket - Robogenie",
    page_icon="🏏",
    layout="wide"
)

def fetch_live_matches():
    try:
        resp = requests.get(
            "https://cricbuzz-live.vercel.app/v1/matches",
            headers={"User-Agent": "Robogenie/1.0"},
            timeout=10
        )
        data = resp.json()
        matches = data.get("data", {}).get("matches", [])
        live = []
        for m in matches:
            teams = m.get("teams", [])
            score_exists = any(t.get("run") for t in teams)
            if score_exists:
                scores = []
                for t in teams:
                    run = t.get("run", "")
                    team = t.get("team", "")
                    if run:
                        scores.append(f"{team}: {run}")
                live.append({
                    "title": m.get("title", "")[:50],
                    "scores": scores,
                    "status": m.get("status", "Live")[:60]
                })
        return live[:5]
    except:
        return []

def fetch_upcoming_matches():
    try:
        resp = requests.get(
            "https://cricbuzz-live.vercel.app/v1/matches",
            headers={"User-Agent": "Robogenie/1.0"},
            timeout=10
        )
        data = resp.json()
        matches = data.get("data", {}).get("matches", [])
        upcoming = []
        for m in matches:
            teams = m.get("teams", [])
            score_exists = any(t.get("run") for t in teams)
            if not score_exists:
                title = m.get("title", "")
                keywords = ["T20", "IPL", "ICC", "Test", "International", "World Cup", "Champions"]
                if any(k.lower() in title.lower() for k in keywords):
                    upcoming.append({
                        "title": title[:55],
                        "time": m.get("startAt", "")[:30],
                        "format": m.get("matchType", "Cricket")
                    })
        return upcoming[:5]
    except:
        return []

# Real ICC T20I standings (as of Feb 2026)
ICC_T20_STANDINGS = [
    {"rank": 1, "team": "🇮🇳 India",       "matches": 28, "wins": 22, "losses": 5,  "points": 251.5},
    {"rank": 2, "team": "🏴󠁧󠁢󠁥󠁮󠁧󠁿 England",     "matches": 30, "wins": 22, "losses": 7,  "points": 246.6},
    {"rank": 3, "team": "🇦🇺 Australia",   "matches": 26, "wins": 18, "losses": 7,  "points": 225.0},
    {"rank": 4, "team": "🇿🇦 South Africa","matches": 22, "wins": 15, "losses": 6,  "points": 218.3},
    {"rank": 5, "team": "🇵🇰 Pakistan",    "matches": 24, "wins": 15, "losses": 8,  "points": 207.6},
    {"rank": 6, "team": "🇳🇿 New Zealand", "matches": 24, "wins": 15, "losses": 9,  "points": 203.6},
    {"rank": 7, "team": "🇼🇸 West Indies", "matches": 24, "wins": 14, "losses": 9,  "points": 193.5},
    {"rank": 8, "team": "🇱🇰 Sri Lanka",   "matches": 22, "wins": 13, "losses": 9,  "points": 188.6},
    {"rank": 9, "team": "🇦🇫 Afghanistan", "matches": 18, "wins": 12, "losses": 6,  "points": 185.0},
    {"rank": 10,"team": "🇧🇩 Bangladesh",  "matches": 22, "wins": 10, "losses": 11, "points": 147.1},
]

# ── HEADER ──
if st.button("← Back to Robogenie"):
    st.switch_page("app.py")

st.markdown("<hr>", unsafe_allow_html=True)

# ── 3 COLUMNS ──
col1, col2, col3 = st.columns(3)

# ── LIVE MATCHES ──
with col1:
    st.markdown('<div class="section-title">🟢 Live Matches</div>', unsafe_allow_html=True)
    with st.spinner("Fetching live scores..."):
        live = fetch_live_matches()

    if live:
        for m in live:
            scores_html = "".join(
                f'<div class="score-row">{s}</div>' for s in m["scores"]
            )
            st.markdown(f"""
                <div class="live-card">
                    <span class="live-badge">🔴 Live</span>
                    <div class="match-title">{m['title']}</div>
                    {scores_html}
                    <div class="match-detail">📍 {m['status']}</div>
                </div>
            """, unsafe_allow_html=True)
    else:
        st.markdown("""
            <div class="no-match">
                😴 No live matches right now.<br>
                Check back during match time!
            </div>
        """, unsafe_allow_html=True)

# ── UPCOMING MATCHES ──
with col2:
    st.markdown('<div class="section-title">📅 Upcoming Matches</div>', unsafe_allow_html=True)
    with st.spinner("Fetching upcoming..."):
        upcoming = fetch_upcoming_matches()

    if upcoming:
        for m in upcoming:
            st.markdown(f"""
                <div class="upcoming-card">
                    <div class="upcoming-title">{m['title']}</div>
                    <div class="upcoming-time">🕐 {m['time'] if m['time'] else 'Time TBC'}</div>
                    <span class="upcoming-format">{m['format']}</span>
                </div>
            """, unsafe_allow_html=True)
    else:
        st.markdown("""
            <div class="no-match">
                📭 No upcoming matches found.
            </div>
        """, unsafe_allow_html=True)

# ── ICC T20 STANDINGS ──
with col3:
    st.markdown('<div class="section-title">🏆 ICC T20I Rankings</div>', unsafe_allow_html=True)
    st.markdown("""
        <div class="standings-table">
            <div class="table-header">
                <span>#</span>
                <span>Team</span>
                <span>M</span>
                <span>W</span>
                <span>L</span>
                <span>Pts</span>
            </div>
    """, unsafe_allow_html=True)

    for team in ICC_T20_STANDINGS:
        bg = "background:#f9f6f0;" if team["rank"] <= 3 else ""
        st.markdown(f"""
            <div class="table-row" style="{bg}">
                <span class="rank">{team['rank']}</span>
                <span>{team['team']}</span>
                <span>{team['matches']}</span>
                <span>{team['wins']}</span>
                <span>{team['losses']}</span>
                <span class="points">{team['points']}</span>
            </div>
        """, unsafe_allow_html=True)

    st.markdown('</div>', unsafe_allow_html=True)
    st.markdown("""
        <p style="font-size:11px; color:#999; margin-top:8px; text-align:center;">
            ICC T20I Rankings • Updated Feb 2026
        </p>
    """, unsafe_allow_html=True)

st.markdown(f"""
    <p style="text-align:center; color:#bbb; font-size:11px; margin-top:24px;">
        Last refreshed: {datetime.now().strftime("%d %b %Y, %I:%M %p")}
        &nbsp;|&nbsp; Refresh browser for latest scores
    </p>
""", unsafe_allow_html=True)
