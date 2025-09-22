import streamlit as st
import requests
import matplotlib.pyplot as plt
from datetime import datetime

# --- CONFIG ---
st.set_page_config(page_title="Weather Forecast App", page_icon="⛅", layout="centered")
st.title("🌦️ Weather Forecast App")
st.write("Get real-time weather updates and 5-day forecast.")

# --- USER INPUT ---
city = st.text_input("Enter City (e.g., London or London,GB)", "London")

# --- Your OpenWeatherMap API Key ---
api_key = "0d6d8ebb525561675a5616a756153c86"   # 🔴 Replace with your own API key

# --- Helper: Try to fix common mistakes (like 'America' → 'Washington,US') ---
default_capitals = {
    "america": "Washington,US",
    "usa": "Washington,US",
    "india": "New Delhi,IN",
    "uk": "London,GB",
    "england": "London,GB",
    "australia": "Canberra,AU",
    "canada": "Ottawa,CA"
}

if city.lower() in default_capitals:
    city = default_capitals[city.lower()]
    st.info(f"ℹ️ Using capital city for '{city}'")

# --- BUTTON ACTION ---
if st.button("Get Weather"):
    try:
        # Build API URLs
        current_url = f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid={api_key}&units=metric"
        forecast_url = f"http://api.openweathermap.org/data/2.5/forecast?q={city}&appid={api_key}&units=metric"

        # Request data
        current_res = requests.get(current_url).json()

        if current_res.get("cod") != 200:
            st.error(f"❌ City not found: {city}. Try format 'City' or 'City,CountryCode'")
        else:
            # --- Current Weather ---
            st.subheader(f"🌍 Current Weather in {current_res['name']}, {current_res['sys']['country']}")
            temp = current_res['main']['temp']
            humidity = current_res['main']['humidity']
            wind = current_res['wind']['speed']
            desc = current_res['weather'][0]['description']

            st.metric("🌡️ Temperature (°C)", f"{temp}")
            st.metric("💧 Humidity (%)", f"{humidity}")
            st.metric("🌬️ Wind Speed (m/s)", f"{wind}")
            st.write(f"**Condition:** {desc.capitalize()}")

            # --- Forecast Weather ---
            forecast_res = requests.get(forecast_url).json()
            st.subheader("📅 5-Day Forecast")

            dates, temps = [], []
            for item in forecast_res['list']:
                dt_txt = item['dt_txt']
                if "12:00:00" in dt_txt:  # Take only noon data
                    dates.append(datetime.strptime(dt_txt, "%Y-%m-%d %H:%M:%S").strftime("%d %b"))
                    temps.append(item['main']['temp'])

            # Plot forecast
            if dates and temps:
                fig, ax = plt.subplots()
                ax.plot(dates, temps, marker='o', linestyle='-', color='b')
                ax.set_title("Temperature Forecast (°C)")
                ax.set_xlabel("Date")
                ax.set_ylabel("Temp (°C)")
                ax.grid(True)
                st.pyplot(fig)
            else:
                st.warning("⚠️ Could not load forecast data.")

    except Exception as e:
        st.error(f"⚠️ Error fetching data: {e}")
