import streamlit as st
import requests
import pandas as pd
import matplotlib.pyplot as plt



# ---------------- Page Config ----------------
st.set_page_config(
    page_title="Stormglass Weather App",
    page_icon="🌦️",
    layout="centered"
)

st.markdown("""
    <style>
    .main{
        padding:2px;
    }
    h1,h2,h3{
        text-align:center:
    }
    input{
        border-radius:40px;
        padding: 10px;
        font-size:16px;
    }
    </style>
    """,unsafe_allow_html=True)
st.markdown("""
<style>
.card {
    background: #ffffff;
    padding: 20px;
    border-radius: 15px;
    text-align: center;
    width: 150px;
    box-shadow: 0px 4px 10px rgba(0,0,0,0.1);
    font-size: 16px;
}
</style>
""", unsafe_allow_html=True)


st.title("🌦️ Stormglass Weather App")
st.caption("Powered by Stormglass • City-based weather analysis")

# ---------------- API KEY ----------------
STORMGLASS_API_KEY = "9b7a4598-eb88-11f0-a148-0242ac130003-9b7a4688-eb88-11f0-a148-0242ac130003"

# ---------------- City Input ----------------
city = st.text_input("🏙️ Enter City Name")

# ---------------- Functions ----------------
def get_lat_lon(city):
    url = "https://nominatim.openstreetmap.org/search"
    params = {"q": city, "format": "json"}
    headers = {"User-Agent": "stormglass-weather-app"}
    response = requests.get(url, params=params, headers=headers)
    data = response.json()
    if data:
        return float(data[0]["lat"]), float(data[0]["lon"])
    return None, None

def weather_condition(cloud):
    if cloud < 20:
        return "☀️ Clear"
    elif cloud < 50:
        return "🌤️ Partly Cloudy"
    elif cloud < 80:
        return "☁️ Cloudy"
    else:
        return "🌧️ Overcast"

# ---------------- Button ----------------
if st.button("Get Weather"):
    if city.strip() == "":
        st.warning("⚠️ Please enter a city name")
    else:
        lat, lon = get_lat_lon(city)

        if lat is None:
            st.error("❌ City not found")
        else:
            url = "https://api.stormglass.io/v2/weather/point"
            params = {
                "lat": lat,
                "lng": lon,
                "params": "airTemperature,humidity,cloudCover,windSpeed",
                "source": "noaa"
            }
            headers = {
                "Authorization": STORMGLASS_API_KEY
            }

            response = requests.get(url, params=params, headers=headers)
            data = response.json()

            if "hours" not in data:
                st.error("⚠️ Weather data unavailable")
            else:
                current = data["hours"][0]

                # ---------------- Current Weather ----------------
                temp = current["airTemperature"]["noaa"]
                humidity = current["humidity"]["noaa"]
                cloud = current["cloudCover"]["noaa"]
                wind = current["windSpeed"]["noaa"]
                condition = weather_condition(cloud)

                st.subheader(f"📍 Weather in {city.title()}")

                col1, col2, col3, col4 = st.columns(4)
                col1.metric("🌡️ Temp (°C)", temp)
                col2.metric("💧 Humidity (%)", humidity)
                col3.metric("☁️ Cloud (%)", cloud)
                col4.metric("🌬️ Wind (m/s)", wind)

                st.info(f"**Condition:** {condition}")

                # ---------------- Forecast Chart ----------------
                st.subheader("📊 Next 24 Hours Temperature Forecast")

                hours = data["hours"][:24]
                times = [h["time"][11:16] for h in hours]
                temps = [h["airTemperature"]["noaa"] for h in hours]

                df = pd.DataFrame({
                    "Time": times,
                    "Temperature (°C)": temps
                })

                fig, ax = plt.subplots()
                ax.plot(df["Time"], df["Temperature (°C)"])
                ax.set_xlabel("Time")
                ax.set_ylabel("Temperature (°C)")
                ax.set_title("24 Hour Forecast")
                plt.xticks(rotation=45)

                st.pyplot(fig)

                st.success("✅ Weather data loaded successfully!")
