import pandas as pd
import plotly.express as px
import requests
import streamlit as st

st.set_page_config(
    page_title="Weather Dashboard",
    page_icon="🌤️",
    layout="wide",
    initial_sidebar_state="expanded",
)

GEOCODE_URL = "https://geocoding-api.open-meteo.com/v1/search"
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"

WEATHER_CODES = {
    0: "Clear sky",
    1: "Mainly clear",
    2: "Partly cloudy",
    3: "Overcast",
    45: "Fog",
    48: "Depositing rime fog",
    51: "Light drizzle",
    53: "Moderate drizzle",
    55: "Dense drizzle",
    61: "Slight rain",
    63: "Moderate rain",
    65: "Heavy rain",
    71: "Slight snow",
    73: "Moderate snow",
    75: "Heavy snow",
    80: "Rain showers",
    81: "Moderate rain showers",
    82: "Violent rain showers",
    95: "Thunderstorm",
}

WEATHER_ICONS = {
    0: "☀️",
    1: "🌤️",
    2: "⛅",
    3: "☁️",
    45: "🌫️",
    48: "🌫️",
    51: "🌦️",
    53: "🌦️",
    55: "🌧️",
    61: "🌧️",
    63: "🌧️",
    65: "⛈️",
    71: "🌨️",
    73: "🌨️",
    75: "❄️",
    80: "🌦️",
    81: "🌧️",
    82: "⛈️",
    95: "⛈️",
}

st.markdown(
    """
    <style>
    .stApp {
        background: linear-gradient(160deg, #f8fafc 0%, #e2e8f0 100%);
    }
    section[data-testid="stSidebar"] {
        background-color: #ffffff;
        border-right: 1px solid #e2e8f0;
    }
    .hero-banner {
        background: linear-gradient(120deg, #0f172a 0%, #1e3a8a 60%, #0284c7 100%);
        color: #ffffff;
        padding: 24px 28px;
        border-radius: 18px;
        margin-bottom: 1.25rem;
        box-shadow: 0 10px 25px rgba(15, 23, 42, 0.14);
    }
    .hero-title {
        font-size: 2rem;
        font-weight: 700;
        margin: 0;
        line-height: 1.2;
    }
    .hero-sub {
        font-size: 0.98rem;
        color: #dbeafe;
        margin-top: 6px;
    }
    div[data-testid="stMetric"] {
        background-color: #ffffff;
        border: 1px solid #e2e8f0;
        border-radius: 14px;
        padding: 16px 20px;
        box-shadow: 0 4px 12px rgba(15, 23, 42, 0.05);
    }
    .panel-card {
        background-color: #ffffff;
        border: 1px solid #e2e8f0;
        border-radius: 16px;
        padding: 18px 20px;
        box-shadow: 0 4px 14px rgba(15, 23, 42, 0.05);
        margin-bottom: 1rem;
    }
    .panel-title {
        font-size: 1.1rem;
        font-weight: 600;
        color: #0f172a;
        margin-bottom: 0.5rem;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_data(ttl=600)
def geocode_city(city_name: str):
    resp = requests.get(
        GEOCODE_URL,
        params={"name": city_name, "count": 1, "language": "en", "format": "json"},
        timeout=10,
    )
    resp.raise_for_status()
    results = resp.json().get("results")
    return results[0] if results else None


@st.cache_data(ttl=600)
def fetch_weather(lat: float, lon: float, timezone: str):
    params = {
        "latitude": lat,
        "longitude": lon,
        "current": "temperature_2m,relative_humidity_2m,apparent_temperature,precipitation,weather_code,wind_speed_10m",
        "hourly": "temperature_2m,relative_humidity_2m,precipitation_probability,wind_speed_10m",
        "daily": "weather_code,temperature_2m_max,temperature_2m_min,precipitation_probability_max",
        "timezone": timezone or "auto",
        "forecast_days": 5,
    }
    resp = requests.get(FORECAST_URL, params=params, timeout=10)
    resp.raise_for_status()
    return resp.json()


def style_plotly_fig(fig, y_title: str, color: str, chart_type: str = "line"):
    if chart_type == "line":
        fig.update_traces(line=dict(color=color, width=3), marker=dict(size=6, color=color))
    else:
        fig.update_traces(marker_color=color, marker_line_width=0)
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=10, r=10, t=16, b=10),
        height=300,
        xaxis=dict(showgrid=False, title=""),
        yaxis=dict(showgrid=True, gridcolor="#e2e8f0", title=y_title),
        font=dict(color="#334155"),
    )
    return fig


with st.sidebar:
    st.header("Location")
    city_input = st.text_input("City", value="Durgapur")
    if st.button("Refresh Forecast", use_container_width=True):
        st.cache_data.clear()
        st.rerun()
    st.caption("Powered by Open-Meteo")

loc = geocode_city(city_input.strip() or "Durgapur")
if not loc:
    st.warning(f"City '{city_input}' not found.")
    st.stop()

place_label = ", ".join(filter(None, [loc.get("name"), loc.get("admin1"), loc.get("country")]))
weather = fetch_weather(loc["latitude"], loc["longitude"], loc.get("timezone", "auto"))
current = weather["current"]

code = current.get("weather_code", -1)
condition = WEATHER_CODES.get(code, "Unknown")
icon = WEATHER_ICONS.get(code, "🌡️")

st.markdown(
    f"""
    <div class="hero-banner">
        <div class="hero-title">{icon} {place_label}</div>
        <div class="hero-sub">Live Open-Meteo conditions &middot; {condition} &middot; Precipitation {current['precipitation']} mm</div>
    </div>
    """,
    unsafe_allow_html=True,
)

c1, c2, c3, c4 = st.columns(4)
c1.metric("Temperature", f"{current['temperature_2m']}°C", f"Feels like {current['apparent_temperature']}°C")
c2.metric("Condition", f"{icon} {condition}")
c3.metric("Humidity", f"{current['relative_humidity_2m']}%")
c4.metric("Wind Speed", f"{current['wind_speed_10m']} km/h")

hourly = weather["hourly"]
hourly_df = pd.DataFrame({
    "Time": pd.to_datetime(hourly["time"][:24]),
    "Temp (°C)": hourly["temperature_2m"][:24],
    "Rain Chance (%)": hourly["precipitation_probability"][:24],
})

daily = weather["daily"]
daily_df = pd.DataFrame({
    "Date": daily["time"],
    "Condition": [
        f"{WEATHER_ICONS.get(c, '🌡️')} {WEATHER_CODES.get(c, 'Unknown')}"
        for c in daily["weather_code"]
    ],
    "Max (°C)": daily["temperature_2m_max"],
    "Min (°C)": daily["temperature_2m_min"],
    "Rain Chance (%)": daily["precipitation_probability_max"],
})

st.markdown("<br>", unsafe_allow_html=True)
left, right = st.columns(2)

with left:
    st.markdown('<div class="panel-card"><div class="panel-title">Next 24 Hours · Temperature</div>', unsafe_allow_html=True)
    temp_fig = px.line(hourly_df, x="Time", y="Temp (°C)", markers=True)
    st.plotly_chart(style_plotly_fig(temp_fig, "°C", "#ea580c", "line"), use_container_width=True)
    st.markdown("</div>", unsafe_allow_html=True)

with right:
    st.markdown('<div class="panel-card"><div class="panel-title">Next 24 Hours · Rain Probability</div>', unsafe_allow_html=True)
    rain_fig = px.bar(hourly_df, x="Time", y="Rain Chance (%)")
    st.plotly_chart(style_plotly_fig(rain_fig, "%", "#0284c7", "bar"), use_container_width=True)
    st.markdown("</div>", unsafe_allow_html=True)

st.markdown('<div class="panel-card"><div class="panel-title">5-Day Forecast</div>', unsafe_allow_html=True)
st.dataframe(
    daily_df,
    use_container_width=True,
    hide_index=True,
    column_config={
        "Max (°C)": st.column_config.NumberColumn(format="%.1f °C"),
        "Min (°C)": st.column_config.NumberColumn(format="%.1f °C"),
        "Rain Chance (%)": st.column_config.ProgressColumn(min_value=0, max_value=100, format="%d%%"),
    },
)
st.markdown("</div>", unsafe_allow_html=True)
