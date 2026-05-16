# === FILE: src/weather.py ===
# WHAT: Fetches current weather data for a given city using two free APIs.
# WHY:  We use Open-Meteo because it requires no API key — zero setup friction.
#       This lets us learn the full request → response → parse cycle first.
# HOW:  This file is one piece of the pipeline. data_handler.py will call
#       get_weather(city) and receive a clean dict back. It doesn't need to
#       know anything about how the data was fetched.

import requests  # WHY: The standard Python library for making HTTP requests to APIs.
import streamlit as st


# --- Step 1: Convert city name to coordinates ---
# WHAT: Open-Meteo's geocoding API takes a city name and returns lat/lon.
# WHY:  Weather APIs don't accept city names directly — they work with
#       coordinates. This is a very common pattern: geocode first, then query.
# HOW:  We send a GET request to the geocoding endpoint with the city name
#       as a query parameter, then extract lat/lon from the JSON response.

def get_coordinates(city_name):
    """Given a city name string, returns (latitude, longitude) as floats."""

    # WHAT: The URL we're calling. The "?name=..." part is a query parameter —
    #       it's how we tell the API which city we want.
    # WHY:  This is the Open-Meteo geocoding endpoint. It's free and needs no key.
    geocoding_url = "https://geocoding-api.open-meteo.com/v1/search"

    # WHAT: Parameters are passed as a dict — requests automatically adds them
    #       to the URL as ?name=...&count=1&language=en&format=json
    # WHY:  count=1 means we only want the top result, not a list of 10 cities.
    params = {
        "name": city_name,
        "count": 1,
        "language": "en",
        "format": "json"
    }

    # WHAT: .get() sends an HTTP GET request and waits for a response.
    # WHY:  GET means "give me data." We use timeout=10 so if the server
    #       is slow or down, our program doesn't freeze forever.
    response = requests.get(geocoding_url, params=params, timeout=10)

    # WHAT: .raise_for_status() checks if the response was an error (4xx or 5xx).
    # WHY:  A successful request returns status 200. Without this check, Python
    #       won't tell you something went wrong — it will just give you an
    #       error page HTML instead of JSON, causing a confusing crash later.
    response.raise_for_status()

    # WHAT: .json() converts the raw JSON text from the server into a Python dict.
    # WHY:  All data from APIs comes as raw text. .json() parses it so we can
    #       access values like data["results"][0]["latitude"].
    data = response.json()

    # WHAT: Check if the "results" key exists and has at least one item.
    # WHY:  If you type a city that doesn't exist, the API returns an empty
    #       results list instead of an error. We need to handle this case
    #       ourselves — the API won't raise an exception for us.
    if not data.get("results"):
        raise ValueError(f"City '{city_name}' not found. Try a different spelling.")

    # WHAT: Extract the first result's coordinates.
    # WHY:  We asked for count=1, so results[0] is always the best match.
    first_result = data["results"][0]
    latitude = first_result["latitude"]
    longitude = first_result["longitude"]

    return latitude, longitude


# --- Step 2: Fetch weather for those coordinates ---
# WHAT: Calls Open-Meteo's weather API with lat/lon and returns a clean dict.
# WHY:  Separating geocoding and weather fetching into two functions keeps
#       each function focused on one job — easier to debug and reuse.
# HOW:  Returns a dict with clean, labeled values that data_handler.py
#       can directly use without knowing anything about the raw API response.

@st.cache_data
def get_weather(latitude, longitude):

    # WHAT: The Open-Meteo weather endpoint URL.
    weather_url = "https://api.open-meteo.com/v1/forecast"

    # WHAT: We ask for specific variables. "current" means right now, not a forecast.
    # WHY:  We only request what we need. Requesting less data = faster response.
    params = {
        "latitude": latitude,
        "longitude": longitude,
        "current": ["temperature_2m", "relative_humidity_2m", "wind_speed_10m", "weather_code"],
        "wind_speed_unit": "kmh",
        "timezone": "auto"  # WHY: auto lets the API figure out the timezone for us.
    }

    response = requests.get(weather_url, params=params, timeout=10)
    response.raise_for_status()
    data = response.json()

    # WHAT: Extract only the fields we need from the deeply nested JSON.
    # WHY:  The raw API response has many fields we don't need. Extracting
    #       only what we want here means the rest of the app doesn't have
    #       to understand the API's data structure — just our clean dict.
    current = data["current"]

    # WHAT: Return a simple, flat dict with human-readable keys.
    # WHY:  Flat dicts are easier to work with than nested ones. This is the
    #       "clean data" contract between this file and data_handler.py.
    return {
        "temperature_c": current["temperature_2m"],
        "humidity_percent": current["relative_humidity_2m"],
        "wind_speed_kmh": current["wind_speed_10m"],
        "weather_code": current["weather_code"]
    }


# --- Quick test block ---
# WHAT: This block only runs when you execute THIS file directly.
# WHY:  When data_handler.py imports get_weather(), this block is skipped.
#       The "if __name__" pattern is how you write testable code in Python —
#       you can run a file standalone to test it without affecting imports.
if __name__ == "__main__":
    print("Testing weather.py with city: London\n")

    # WHAT: Call our function and store the result.
    latitude,longitude = get_coordinates("London")
    weather_data = get_weather(51.5074,-0.1278)

    # WHAT: Print the raw result so you can see exactly what the function returns.
    # WHY:  On Day 1, printing to terminal is how we verify things work.
    #       We always inspect real data before building UI on top of it.
    print("Raw result from get_weather():")
    print(weather_data)
