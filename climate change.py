import streamlit as st
import requests
import pandas as pd
import plotly.express as px
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score

# Page Setup
st.set_page_config(page_title="Rain Predictor Prototype", page_icon="🌧️", layout="wide")
st.title("🌧️ Rain Prediction System - Prototype")
st.write("Predicts Tomorrow's Rain using **Previous Year Data + Today's Climate**")

# Sidebar - Location Selection
st.sidebar.header("📍 Select Location")
location_option = st.sidebar.selectbox(
    "Choose City:",
    ["Salem", "Chennai", "Coimbatore", "Madurai", "Trichy", "Erode", "Other"]
)
if location_option == "Other":
    city = st.sidebar.text_input("Enter City Name:", "Salem")
else:
    city = location_option

st.sidebar.info(f"Selected City: **{city}**")

# Functions
def get_coordinates(city_name):
    url = f"https://geocoding-api.open-meteo.com/v1/search?name={city_name}&count=1&language=en&format=json"
    res = requests.get(url).json()
    if 'results' not in res:
        return None, None
    return res['results'][0]['latitude'], res['results'][0]['longitude']

def get_historical_data(lat, lon):
    url = f"https://archive-api.open-meteo.com/v1/archive?latitude={lat}&longitude={lon}&start_date=2025-01-01&end_date=2026-12-10&daily=temperature_2m_max,precipitation_sum,relative_humidity_2m_mean,pressure_msl_mean,wind_speed_10m_max&timezone=Asia%2FKolkata"
    data = requests.get(url).json()
    df = pd.DataFrame({
        'date': pd.to_datetime(data['daily']['time']),
        'temp': data['daily']['temperature_2m_max'],
        'humidity': data['daily']['relative_humidity_2m_mean'],
        'pressure': data['daily']['pressure_msl_mean'],
        'wind_speed': data['daily']['wind_speed_10m_max'],
        'rain_mm': data['daily']['precipitation_sum']
    })
    df['tomorrow_rain'] = (df['rain_mm'].shift(-1) > 0).astype(int)
    df['prev_year_rain'] = (df['rain_mm'].shift(365) > 0).astype(int)
    df = df.dropna()
    return df

def get_today_weather(lat, lon):
    url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&current=temperature_2m,relative_humidity_2m,pressure_msl,wind_speed_10m,precipitation&timezone=Asia%2FKolkata"
    data = requests.get(url).json()
    return data['current']

# Main Button
if st.button("🔮 PREDICT TOMORROW'S RAIN", use_container_width=True):
    with st.spinner(f"Collecting Data for {city}..."):
        lat, lon = get_coordinates(city)
        if lat is None:
            st.error("City Not Found!")
        else:
            df = get_historical_data(lat, lon)
            today = get_today_weather(lat, lon)

            # Train Model
            X = df[['temp', 'humidity', 'pressure', 'wind_speed', 'prev_year_rain']]
            y = df['tomorrow_rain']
            X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
            model = RandomForestClassifier(n_estimators=100, random_state=42)
            model.fit(X_train, y_train)
            acc = accuracy_score(y_test, model.predict(X_test)) * 100

            # Previous Year Same Day
            prev_year_row = df[df['date'] == '2025-12-11']
            prev_rain_val = int(prev_year_row.iloc[0]['rain_mm'] > 0) if len(prev_year_row) > 0 else 0
            prev_rain_mm = float(prev_year_row.iloc[0]['rain_mm']) if len(prev_year_row) > 0 else 0

            # Predict
            input_data = [[today['temperature_2m'], today['relative_humidity_2m'], today['pressure_msl'], today['wind_speed_10m'], prev_rain_val]]
            pred = model.predict(input_data)[0]
            prob = model.predict_proba(input_data)[0][1] * 100

            # 1. TOP 3 COLUMNS - Today's Climate
            st.subheader(f"📊 Today's Climate in {city} - 11 Dec 2026")
            col1, col2, col3, col4 = st.columns(4)
            col1.metric("Temperature", f"{today['temperature_2m']}°C")
            col2.metric("Humidity", f"{today['relative_humidity_2m']}%")
            col3.metric("Pressure", f"{today['pressure_msl']} hPa")
            col4.metric("Wind Speed", f"{today['wind_speed_10m']} km/h")

            # 2. Comparison - Today vs Previous Year
            st.subheader("📅 Today vs Previous Year Comparison")
            comp_col1, comp_col2 = st.columns(2)
            comp_col1.info(f"**Today (2026):** Temp {today['temperature_2m']}°C, Humidity {today['relative_humidity_2m']}%")
            comp_col2.warning(f"**Previous Year Same Day (2025):** Rain {prev_rain_mm} mm - {'Yes, It Rained' if prev_rain_val==1 else 'No Rain'}")

            # 3. Final Prediction Box
            st.subheader("🎯 Final Prediction")
            if pred == 1:
                st.success(f"### YES! It Will Rain Tomorrow in {city} 🌧️\n**Probability: {prob:.1f}%**\nSuggestion: Take Umbrella!")
            else:
                st.info(f"### NO Rain Tomorrow in {city} ☀️\n**Rain Probability: {prob:.1f}% Only**\nSuggestion: No Need For Umbrella.")

            # 4. Graph - Last 30 Days Rain
            st.subheader("📈 Last 30 Days Rainfall Pattern")
            last_30 = df.tail(30)
            fig = px.bar(last_30, x='date', y='rain_mm', title=f"Rainfall in {city} - Last 30 Days", color='rain_mm', color_continuous_scale='Blues')
            st.plotly_chart(fig, use_container_width=True)

            st.write(f"**Model Accuracy:** {acc:.2f}% | **Training Records:** {len(df)} days")

else:
    st.info("👈 Select your city from left side and click PREDICT button to see prototype working.")
    st.image("https://cdn-icons-png.flaticon.com/512/1163/1163624.png", width=200)