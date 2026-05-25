import streamlit as st
import os
from dotenv import load_dotenv
from openai import OpenAI
from data.hotels import hotels
from data.days import DAY_12_05

# CONFIG MUSI BYĆ NA GÓRZE
st.set_page_config(
    page_title="Japan Travel Dashboard",
    page_icon="🇯🇵",
    layout="wide"
)

# LOAD ENV
load_dotenv()

# LOGIN
if "authenticated" not in st.session_state:
    st.session_state.authenticated = False

if not st.session_state.authenticated:
    password = st.text_input(
        "🔐 Hasło dostępu",
        type="password",
        key="login_password"
    )

    if password == st.secrets["APP_PASSWORD"]:
        st.session_state.authenticated = True
        st.rerun()
    elif password:
        st.error("Niepoprawne hasło")
        st.stop()
    else:
        st.stop()

# OPENAI
client = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY")
)

# LAYOUT
col1, col2 = st.columns([1, 3])

with col1:
    st.subheader("📍 Miasta")

    selected_city = st.radio(
        "Wybierz miasto",
        [
            "🇨🇳 Pekin",
            "🇯🇵 Tokio",
            "🌊 Kamakura",
            "⛰️ Hakone",
            "⛩️ Kioto",
            "🍜 Osaka"
        ]
    )

with col2:
    st.subheader(f"📊 Dashboard — {selected_city}")
    st.markdown(f"## 📅 {DAY_12_05['date']} — {DAY_12_05['title']}")
    with st.expander("🏯 Zwiedzanie", expanded=True):
        for place in DAY_12_05["places"]:
            st.markdown(f"### {place['name']}")
            st.write(place["description"])

    with st.expander("🍜 Jedzenie"):
        for item in DAY_12_05["food"]["recommendations"]:
            st.write(f"• {item}")

    with st.expander("🚇 Transport"):
        st.write(f"Głównie: {DAY_12_05['transport']['main']}")
        st.write(f"Czas spaceru: {DAY_12_05['transport']['walk_time']}")

        for route in DAY_12_05["transport"]["route"]:
            st.write(f"• {route}")

    with st.expander("🎌 Kultura"):
        for tip in DAY_12_05["culture"]:
            st.write(f"• {tip}")

    city_name = selected_city.split(" ", 1)[1]

    city_hotels = [
        hotel for hotel in hotels
        if hotel["city"] == city_name
    ]

       # HOTEL
    if city_hotels:
        hotel = city_hotels[0]

        st.markdown("### 🏨 Nocleg")
        st.info(
            f"**{hotel['hotel']}** | "
            f"{hotel['stay']} | "
            f"{hotel['link']}"
        )
    
    else:
        st.info("Brak danych hotelowych dla tego miasta")

    st.divider()
    st.markdown("### 🏨 Nocleg")

    # VOICE
    st.markdown("### 🎤 Voice Guide")

    if st.button("🎤 Odsłuchaj dzień", key="voice_button"):
        voice_text = " ".join(
        [
            f"{place['name']}. {place['description']}"
            for place in DAY_12_05["places"]
        ]
    )

        speech_file = f"{city_name}.mp3"

        with client.audio.speech.with_streaming_response.create(
            model="tts-1",
            voice="alloy",
            input=voice_text
        ) as response:
            response.stream_to_file(speech_file)

        st.audio(speech_file, format="audio/mp3")
        st.success("Audio gotowe")

    st.divider()

    # AI GUIDE
    st.markdown("### 🤖 AI Guide")

    user_question = st.text_input(
        "Zapytaj o miasto",
        placeholder="np. gdzie zjeść ramen?",
        key="city_question"
    )

    if st.button("Zapytaj AI", key="ai_button"):
        if user_question:
            with st.spinner("AI przygotowuje odpowiedź..."):
                response = client.chat.completions.create(
                    model="gpt-4o-mini",
                    messages=[
                        {
                            "role": "system",
                            "content": "Jesteś przewodnikiem po Japonii."
                        },
                        {
                            "role": "user",
                            "content": f"{city_name}: {user_question}"
                        }
                    ]
                )

                st.success(response.choices[0].message.content)
        else:
            st.warning("Wpisz pytanie")

print("update from dev1")