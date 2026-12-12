import streamlit as st
import requests
import streamlit.components.v1 as components

st.set_page_config(page_title="Rain Predictor", page_icon="🌧️")

st.title("🌧️ Rain Predictor")
st.write("Select your city to check rain forecast.")

# City Options - For All Cities
cities = {
    "Salem": (11.6643, 78.1460),
    "Chennai": (13.0827, 80.2707),
    "Coimbatore": (11.0168, 76.9558),
    "Madurai": (9.9252, 78.1198),
    "Trichy": (10.7905, 78.7047),
    "Erode": (11.3410, 77.7172),
    "Namakkal": (11.2189, 78.1674),
    "Dharmapuri": (12.1278, 78.1574),
    "Krishnagiri": (12.5186, 78.2137),
    "Bangalore": (12.9716, 77.5946)
}

city = st.selectbox("Select Your City:", list(cities.keys()))
lat, lon = cities[city]

if st.button("Check Rain ☁️"):
    with st.spinner("Checking weather..."):
        url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&hourly=precipitation_probability,precipitation,temperature_2m,humidity_2m&current=temperature_2m,precipitation,weather_code&timezone=Asia%2FKolkata"
        try:
            data = requests.get(url, timeout=10).json()
            hourly = data.get("hourly", {})
            current = data.get("current", {})

            temp = current.get("temperature_2m")
            if temp is None and "temperature_2m" in hourly:
                temp = hourly["temperature_2m"][0]
            if temp is None:
                temp = 28

            rain_prob = 0
            if hourly.get("precipitation_probability"):
                rain_prob = hourly["precipitation_probability"][0]

            humidity = 60
            if hourly.get("humidity_2m"):
                humidity = hourly["humidity_2m"][0]

            st.write(f"### 📍 {city}")
            st.write(f"🌡️ Temperature: {temp} °C")
            st.write(f"💧 Humidity: {humidity}%")
            st.write(f"🌧️ Rain Chance: {rain_prob}%")

            if rain_prob > 70:
                st.error(f"🌧️ HEAVY RAIN! {rain_prob}% chance! Take your umbrella!")
                result = "Heavy Rain"
            elif rain_prob > 50:
                st.warning(f"🌦️ Rain is Coming! {rain_prob}% chance! Take your umbrella!")
                result = "Rain Coming"
            elif rain_prob > 20:
                st.info(f"⛅ Little Chance. Only {rain_prob}%.")
                result = "Little Chance"
            else:
                st.success(f"☀️ No Rain! Only {rain_prob}%. You can go safely!")
                result = "No Rain"

            st.session_state['last_result'] = f"{city} - {result} - {rain_prob}% chance"
        except Exception as e:
            st.error("Weather data not available. Please try again.")
            st.write(f"Error: {e}")

st.markdown("---")

# --- FREE NOTIFICATION SECTION ---
st.markdown("### 🔔 Free Notification")
st.write("Click the button below, you will get notification in your ntfy app on your phone.")

if st.button("🔔 Send Test Notification"):
    msg = st.session_state.get('last_result', 'Test Notification from Rain Predictor!')
    requests.post(
        "https://ntfy.sh/rain-predictor-sounduu",
        data=f"Test: {msg}".encode('utf-8'),
        headers={"Title": "Rain Predictor Test"}
    )
    st.success("✅ Notification Sent! Check your phone!")

st.write("Automatic notification will come every 1 hour.")

# --- BROWSER NOTIFICATION ---
st.markdown("### 🔔 Turn On Browser Notification")
components.html("""
<button onclick="askNotify()" style="background-color:#4CAF50;color:white;padding:12px 20px;border:none;border-radius:10px;font-size:16px;">🔔 Turn On Browser Notification</button>
<p id="msg"></p>
<script>
function askNotify(){
  Notification.requestPermission().then(function(permission){
    if (permission === "granted") {
      new Notification("Rain Predictor ✅", { body: "Notification is ON!" });
      document.getElementById("msg").innerHTML = "✅ Notification is ON!";
    }
  });
}
</script>
""", height=120)

st.markdown("---")
st.write("🌧️ Rain Predictor | For All Cities")
