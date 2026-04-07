import streamlit as st
import os
from dotenv import load_dotenv
from openai import OpenAI
from data.hotels import hotels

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

    city_name = selected_city.split(" ", 1)[1]

    city_hotels = [
        hotel for hotel in hotels
        if hotel["city"] == city_name
    ]

    # HOTEL
    if city_hotels:
        st.markdown("### 🏨 Nocleg")

        for hotel in city_hotels:
            st.markdown(f"""
            **🏨 Hotel:** {hotel['hotel']}  
            **📅 Pobyt:** {hotel['stay']}  
            **🔗 Link:** {hotel['link']}
            """)
    else:
        st.info("Brak danych hotelowych dla tego miasta")

    st.divider()

    # VOICE
    st.markdown("### 🎤 Voice Guide")

    if st.button("🎤 Odsłuchaj dzień", key="voice_button"):
        voice_text = f"Plan dnia dla miasta {city_name}"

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