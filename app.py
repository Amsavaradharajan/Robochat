import streamlit as st
import ollama
import json
import os
import requests
from datetime import datetime
from streamlit_mic_recorder import mic_recorder
import speech_recognition as sr
import io
from pydub import AudioSegment

CHAT_DIR = "chats"
os.makedirs(CHAT_DIR, exist_ok=True)

def load_all_chats():
    chats = {}
    for file in sorted(os.listdir(CHAT_DIR)):
        if file.endswith(".json"):
            with open(f"{CHAT_DIR}/{file}", "r") as f:
                try:
                    chats[file[:-5]] = json.load(f)
                except:
                    pass
    return chats

def save_chat(chat_id, messages):
    with open(f"{CHAT_DIR}/{chat_id}.json", "w") as f:
        json.dump(messages, f)

def delete_chat(chat_id):
    path = f"{CHAT_DIR}/{chat_id}.json"
    if os.path.exists(path):
        os.remove(path)

def get_chat_title(messages):
    for m in messages:
        if m["role"] == "user":
            return m["content"][:35] + ("..." if len(m["content"]) > 35 else "")
    return "New Chat"

def group_chats_by_date(chats):
    today = datetime.now().date()
    groups = {"Today": {}, "Yesterday": {}, "Previous 7 Days": {}, "Older": {}}
    for chat_id, messages in sorted(chats.items(), reverse=True):
        try:
            chat_date = datetime.strptime(chat_id, "%Y%m%d_%H%M%S").date()
            diff = (today - chat_date).days
            if diff == 0:
                groups["Today"][chat_id] = messages
            elif diff == 1:
                groups["Yesterday"][chat_id] = messages
            elif diff <= 7:
                groups["Previous 7 Days"][chat_id] = messages
            else:
                groups["Older"][chat_id] = messages
        except:
            groups["Older"][chat_id] = messages
    return groups

def transcribe_audio(audio_bytes):
    recognizer = sr.Recognizer()
    try:
        audio_segment = AudioSegment.from_file(io.BytesIO(audio_bytes))
        wav_io = io.BytesIO()
        audio_segment.export(wav_io, format="wav")
        wav_io.seek(0)
        with sr.AudioFile(wav_io) as source:
            audio_data = recognizer.record(source)
            text = recognizer.recognize_google(audio_data)
            return text
    except sr.UnknownValueError:
        return "ERROR: Could not understand audio."
    except sr.RequestError:
        return "ERROR: Internet needed."
    except Exception as e:
        return f"ERROR: {str(e)}"

def get_seattle_weather():
    try:
        headers = {"User-Agent": "Robogenie/1.0"}
        point_resp = requests.get("https://api.weather.gov/points/47.6062,-122.3321", headers=headers, timeout=10)
        forecast_url = point_resp.json()["properties"]["forecastHourly"]
        forecast_resp = requests.get(forecast_url, headers=headers, timeout=10)
        current = forecast_resp.json()["properties"]["periods"][0]
        temp_f = current["temperature"]
        temp_c = round((temp_f - 32) * 5/9, 1)
        condition = current["shortForecast"]
        wind = current["windSpeed"]
        humidity = current.get("relativeHumidity", {}).get("value", "N/A")
        c = condition.lower()
        emoji = "☀️" if "sunny" in c or "clear" in c else "⛅" if "partly" in c else "🌧️" if "rain" in c else "⛈️" if "thunder" in c else "❄️" if "snow" in c else "🌫️" if "fog" in c else "☁️"
        return {"success": True, "temp_f": temp_f, "temp_c": temp_c,
                "condition": condition, "wind": wind, "humidity": humidity, "emoji": emoji}
    except:
        return {"success": False}

def get_cricket_live():
    try:
        resp = requests.get(
            "https://cricbuzz-live.vercel.app/v1/matches",
            headers={"User-Agent": "Robogenie/1.0"}, timeout=8
        )
        matches = resp.json().get("data", {}).get("matches", [])
        live = []
        for m in matches:
            teams = m.get("teams", [])
            if any(t.get("run") for t in teams):
                scores = [f"{t.get('team','')}: {t.get('run','')}" for t in teams if t.get("run")]
                live.append({"title": m.get("title", "")[:40], "scores": scores})
        return live[:2]
    except:
        return []

def get_today_holidays():
    today = datetime.now()
    us_holidays = {
        (1,1):"🇺🇸 New Year's Day",(1,20):"🇺🇸 MLK Day",(2,17):"🇺🇸 Presidents' Day",
        (5,26):"🇺🇸 Memorial Day",(6,19):"🇺🇸 Juneteenth",(7,4):"🇺🇸 Independence Day",
        (9,1):"🇺🇸 Labor Day",(10,13):"🇺🇸 Columbus Day",(11,11):"🇺🇸 Veterans Day",
        (11,27):"🇺🇸 Thanksgiving",(12,25):"🇺🇸 Christmas",
    }
    india_holidays = {
        (1,14):"🇮🇳 Pongal",(1,15):"🇮🇳 Pongal Day 2",(1,26):"🇮🇳 Republic Day",
        (2,26):"🇮🇳 Maha Shivaratri",(3,14):"🇮🇳 Holi",(4,6):"🇮🇳 Ugadi",
        (4,14):"🇮🇳 Tamil New Year",(4,18):"🇮🇳 Good Friday",(5,1):"🇮🇳 Labour Day",
        (8,15):"🇮🇳 Independence Day",(10,2):"🇮🇳 Gandhi Jayanti",
        (10,20):"🇮🇳 Dussehra",(11,1):"🇮🇳 Diwali",(12,25):"🇮🇳 Christmas",
    }
    key = (today.month, today.day)
    holidays = []
    if key in us_holidays:
        holidays.append(us_holidays[key])
    if key in india_holidays:
        holidays.append(india_holidays[key])
    return holidays

def get_today_funfact():
    try:
        today = datetime.now()
        url = f"https://en.wikipedia.org/api/rest_v1/feed/onthisday/events/{today.month:02d}/{today.day:02d}"
        resp = requests.get(url, headers={"User-Agent": "Robogenie/1.0"}, timeout=8)
        events = resp.json().get("events", [])
        facts = []
        for e in events[:3]:
            year = e.get("year", "")
            text = e.get("text", "")[:90]
            facts.append(f"📅 {year}: {text}")
        return facts
    except:
        return []

st.set_page_config(page_title="Robogenie", page_icon="🤖", layout="wide", initial_sidebar_state="expanded")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&display=swap');
* { box-sizing: border-box; margin: 0; padding: 0; }
.stApp { background-color: #f7f4ef; font-family: 'Inter', sans-serif; }
#MainMenu, footer, header, [data-testid="stToolbar"] { visibility: hidden; }
.stDeployButton { display: none; }
[data-testid="stSidebar"] { background-color: #ede8df !important; border-right: 1px solid #ddd6c9; }
[data-testid="stSidebar"] > div { padding: 0px !important; }
.stTextInput input { background-color: #e4ddd3 !important; border: none !important; border-radius: 8px !important; font-size: 13px !important; color: #333 !important; padding: 8px 12px !important; }
.stButton > button { background: transparent !important; border: none !important; color: #444 !important; font-size: 13px !important; text-align: left !important; padding: 6px 8px !important; width: 100% !important; border-radius: 6px !important; white-space: nowrap !important; overflow: hidden !important; text-overflow: ellipsis !important; font-family: 'Inter', sans-serif !important; }
.stButton > button:hover { background: #ddd6c9 !important; color: #1a1a1a !important; }
[data-testid="stChatMessage"] { background: transparent !important; border: none !important; padding: 4px 0 !important; }
[data-testid="stChatInput"] { background: #ffffff !important; border: 1px solid #ddd6c9 !important; border-radius: 16px !important; box-shadow: 0 2px 8px rgba(0,0,0,0.05) !important; }
[data-testid="stChatInput"] textarea { background: transparent !important; font-size: 15px !important; color: #1a1a1a !important; font-family: 'Inter', sans-serif !important; }
hr { border-color: #ddd6c9 !important; margin: 8px 0 !important; }

/* Weather */
.weather-box { background: linear-gradient(135deg, #1a6b9a, #2196c4); border-radius: 12px; padding: 14px 16px; margin: 8px 12px; color: white; }
.weather-city { font-size: 11px; font-weight: 600; text-transform: uppercase; letter-spacing: 0.5px; opacity: 0.8; margin-bottom: 6px; }
.weather-main { display: flex; align-items: center; justify-content: space-between; }
.weather-temp { font-size: 28px; font-weight: 700; line-height: 1; }
.weather-emoji { font-size: 32px; }
.weather-condition { font-size: 12px; opacity: 0.9; margin-top: 6px; }
.weather-details { display: flex; gap: 12px; margin-top: 8px; font-size: 11px; opacity: 0.8; }

/* Cricket sidebar */
.cricket-box { background: linear-gradient(135deg, #1a4a1a, #2d7a2d); border-radius: 12px; padding: 12px 14px; margin: 6px 12px; color: white; }
.cricket-title { font-size: 11px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.5px; opacity: 0.85; margin-bottom: 8px; }
.cricket-match { background: rgba(255,255,255,0.12); border-radius: 8px; padding: 8px 10px; margin-bottom: 6px; }
.cricket-match:last-child { margin-bottom: 0; }
.cricket-match-name { font-size: 11px; font-weight: 600; margin-bottom: 4px; line-height: 1.3; }
.cricket-score { font-size: 12px; color: #90EE90; font-weight: 700; }
.cricket-no-match { font-size: 11px; opacity: 0.75; text-align: center; padding: 6px 0; }

/* Sidebar action buttons */
.news-btn > button { background: #c96442 !important; color: white !important; border-radius: 8px !important; font-weight: 600 !important; margin: 0 8px !important; width: calc(100% - 16px) !important; }
.cricket-btn > button { background: #2d7a2d !important; color: white !important; border-radius: 8px !important; font-weight: 600 !important; margin: 0 8px !important; width: calc(100% - 16px) !important; }
.website-link { display: block; background: #1a1a6e; color: white !important; border-radius: 8px; font-weight: 600; font-size: 13px; text-align: center; padding: 8px 12px; margin: 0 8px; text-decoration: none !important; font-family: 'Inter', sans-serif; }

/* Welcome widgets */
.today-widget { background: #ffffff; border-radius: 14px; padding: 16px; border: 1px solid #e8e2d9; box-shadow: 0 2px 8px rgba(0,0,0,0.04); height: 100%; }
.widget-header { font-size: 11px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.5px; margin-bottom: 10px; }
.widget-item { font-size: 13px; color: #444; padding: 5px 0; border-bottom: 1px solid #f0ece3; line-height: 1.5; }
.widget-item:last-child { border-bottom: none; }

/* Hide voice label on welcome */
.hide-voice-label { display: none !important; }

::-webkit-scrollbar { width: 4px; }
::-webkit-scrollbar-track { background: transparent; }
::-webkit-scrollbar-thumb { background: #c9c0b3; border-radius: 4px; }
</style>
""", unsafe_allow_html=True)

# ── INIT STATE ──
if "chats" not in st.session_state:
    st.session_state.chats = load_all_chats()
if "current_chat" not in st.session_state:
    chat_id = datetime.now().strftime("%Y%m%d_%H%M%S")
    st.session_state.chats[chat_id] = []
    st.session_state.current_chat = chat_id
    save_chat(chat_id, [])
if "weather_data" not in st.session_state:
    st.session_state.weather_data = None
if "weather_fetched" not in st.session_state:
    st.session_state.weather_fetched = None
if "cricket_data" not in st.session_state:
    st.session_state.cricket_data = None
if "cricket_fetched" not in st.session_state:
    st.session_state.cricket_fetched = None
if "funfacts" not in st.session_state:
    st.session_state.funfacts = None
if "facts_fetched" not in st.session_state:
    st.session_state.facts_fetched = None

# ── SIDEBAR ──
with st.sidebar:

    # Weather
    now = datetime.now()
    if (st.session_state.weather_data is None or st.session_state.weather_fetched is None or
            (now - st.session_state.weather_fetched).seconds > 1800):
        weather = get_seattle_weather()
        st.session_state.weather_data = weather
        st.session_state.weather_fetched = now
    else:
        weather = st.session_state.weather_data

    st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)

    if weather and weather.get("success"):
        st.markdown(f"""
            <div class="weather-box">
                <div class="weather-city">📍 Seattle, WA</div>
                <div class="weather-main">
                    <div class="weather-temp">{weather['temp_f']}°F</div>
                    <div class="weather-emoji">{weather['emoji']}</div>
                </div>
                <div class="weather-condition">{weather['condition']}</div>
                <div class="weather-details">
                    <span>🌡️ {weather['temp_c']}°C</span>
                    <span>💨 {weather['wind']}</span>
                    <span>💧 {weather['humidity']}%</span>
                </div>
            </div>
        """, unsafe_allow_html=True)

    # Cricket live
    if (st.session_state.cricket_data is None or st.session_state.cricket_fetched is None or
            (now - st.session_state.cricket_fetched).seconds > 300):
        cricket = get_cricket_live()
        st.session_state.cricket_data = cricket
        st.session_state.cricket_fetched = now
    else:
        cricket = st.session_state.cricket_data

    if cricket:
        matches_html = "".join(f"""
            <div class="cricket-match">
                <div class="cricket-match-name">{m['title']}</div>
                <div class="cricket-score">{"<br>".join(m['scores'])}</div>
            </div>""" for m in cricket)
        st.markdown(f'<div class="cricket-box"><div class="cricket-title">🏏 Cricket Live</div>{matches_html}</div>', unsafe_allow_html=True)
    else:
        st.markdown('<div class="cricket-box"><div class="cricket-title">🏏 Cricket</div><div class="cricket-no-match">😴 No live matches now</div></div>', unsafe_allow_html=True)

    # Action buttons
    st.markdown('<div class="news-btn">', unsafe_allow_html=True)
    if st.button("📰 Today's News", use_container_width=True):
        st.switch_page("pages/news.py")
    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('<div class="cricket-btn">', unsafe_allow_html=True)
    if st.button("🏏 Cricket Center", use_container_width=True):
        st.switch_page("pages/cricket.py")
    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown("""
        <a href="https://robogenie.org/" target="_blank" class="website-link">
            🌐 Visit Robogenie.org
        </a>
    """, unsafe_allow_html=True)

    st.markdown("<hr>", unsafe_allow_html=True)

    search = st.text_input("", placeholder="🔍  Search chats...",
                           label_visibility="collapsed", key="search_input")
    st.markdown("<hr>", unsafe_allow_html=True)

    grouped = group_chats_by_date(st.session_state.chats)
    for group_name, group_chats in grouped.items():
        if not group_chats:
            continue
        filtered = {k: v for k, v in group_chats.items()
                    if not search or search.lower() in get_chat_title(v).lower()}
        if not filtered:
            continue
        st.markdown(f'<div style="padding:10px 16px 4px 16px; font-size:11px; font-weight:600; color:#999; text-transform:uppercase; letter-spacing:0.5px;">{group_name}</div>', unsafe_allow_html=True)
        for chat_id, messages in filtered.items():
            title = get_chat_title(messages)
            is_active = chat_id == st.session_state.current_chat
            c1, c2 = st.columns([5, 1])
            with c1:
                if st.button(f"{'> ' if is_active else ''}{title}", key=f"chat_{chat_id}"):
                    st.session_state.current_chat = chat_id
                    st.rerun()
            with c2:
                if st.button("x", key=f"del_{chat_id}"):
                    delete_chat(chat_id)
                    del st.session_state.chats[chat_id]
                    if st.session_state.current_chat == chat_id:
                        remaining = sorted(st.session_state.chats.keys(), reverse=True)
                        if remaining:
                            st.session_state.current_chat = remaining[0]
                        else:
                            new_id = datetime.now().strftime("%Y%m%d_%H%M%S")
                            st.session_state.chats[new_id] = []
                            st.session_state.current_chat = new_id
                            save_chat(new_id, [])
                    st.rerun()

# ── MAIN AREA ──
current_messages = st.session_state.chats.get(st.session_state.current_chat, [])

# ── WELCOME SCREEN ──
if not current_messages:

    st.markdown("""
        <div style="text-align:center; margin:28px 0 24px 0;">
            <h1 style="font-size:32px; font-weight:600; color:#1a1a1a;
                       font-family:'Georgia', serif; margin-bottom:6px;">
                Hi, I'm Robogenie 👋
            </h1>
            <p style="font-size:15px; color:#999;">How can I help you today?</p>
        </div>
    """, unsafe_allow_html=True)

    # Fetch fun facts once per day
    today_key = datetime.now().strftime("%Y%m%d")
    if st.session_state.funfacts is None or st.session_state.facts_fetched != today_key:
        st.session_state.funfacts = get_today_funfact()
        st.session_state.facts_fetched = today_key

    holidays = get_today_holidays()
    funfacts = st.session_state.funfacts
    today_str = datetime.now().strftime("%B %d, %Y")

    # Side by side: Holidays | Fun Facts
    col1, col2 = st.columns(2)

    with col1:
        if holidays:
            holidays_html = "".join(f'<div class="widget-item">{h}</div>' for h in holidays)
        else:
            holidays_html = '<div class="widget-item" style="color:#aaa;">No US or Indian holidays today</div>'

        st.markdown(f"""
            <div class="today-widget" style="border-top:3px solid #e74c3c;">
                <div class="widget-header" style="color:#e74c3c;">
                    🎉 Holidays Today — {today_str}
                </div>
                {holidays_html}
            </div>
        """, unsafe_allow_html=True)

    with col2:
        if funfacts:
            facts_html = "".join(f'<div class="widget-item">{f}</div>' for f in funfacts)
        else:
            facts_html = '<div class="widget-item" style="color:#aaa;">Could not load fun facts</div>'

        st.markdown(f"""
            <div class="today-widget" style="border-top:3px solid #27ae60;">
                <div class="widget-header" style="color:#27ae60;">
                    💡 On This Day in History
                </div>
                {facts_html}
            </div>
        """, unsafe_allow_html=True)

    # Hide voice label on welcome screen
    st.markdown("""
        <style>
        .element-container:has(> .stMarkdown > p > strong) { display: none; }
        </style>
    """, unsafe_allow_html=True)

# ── CHAT MESSAGES ──
for message in current_messages:
    if message["role"] == "user":
        with st.chat_message("user"):
            st.markdown(message["content"])
    else:
        with st.chat_message("assistant"):
            st.markdown("**Robogenie**")
            st.markdown(message["content"])

# ── VOICE INPUT ──
# Only show label when chatting
if current_messages:
    st.markdown("**🎤 Voice Input:**")

audio = mic_recorder(
    start_prompt="🎤 Click to Speak",
    stop_prompt="⏹️ Stop Recording",
    just_once=True,
    use_container_width=False,
    key="mic"
)

prompt = None
if audio and audio.get("bytes"):
    with st.spinner("🎤 Converting voice to text..."):
        transcript = transcribe_audio(audio["bytes"])
    if transcript.startswith("ERROR"):
        st.error(transcript)
    else:
        st.success(f"🎤 You said: **{transcript}**")
        prompt = transcript

text_prompt = st.chat_input("Message Robogenie... or use 🎤 above to speak")
if text_prompt:
    prompt = text_prompt

if prompt:
    current_messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)
    with st.chat_message("assistant"):
        st.markdown("**Robogenie**")
        with st.spinner("Robogenie is thinking..."):
            response = ollama.chat(model="llama3", messages=current_messages)
            answer = response["message"]["content"]
        st.markdown(answer)
        current_messages.append({"role": "assistant", "content": answer})
    st.session_state.chats[st.session_state.current_chat] = current_messages
    save_chat(st.session_state.current_chat, current_messages)
    st.rerun()
