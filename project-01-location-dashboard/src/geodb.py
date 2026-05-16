# === FILE: src/cost_of_living.py ===
# WHAT: Fetches up to 5 city matches, sorted by population.
# WHY:  This allows the user to pick the "correct" city from a list,
#       solving the "London Lakes vs. London UK" problem.
# HOW:  We change the API 'limit' to 5 and add a 'sort' parameter.

import os
import requests
import streamlit as st
from dotenv import load_dotenv

load_dotenv()

@st.cache_data
def get_city_candidates(city_name):
    """Fetches up to 5 city candidates, sorted by population."""

    api_key = os.getenv("RAPIDAPI_KEY")
    if not api_key:
        return {"error": "RAPIDAPI_KEY not found in .env"}

    url = "https://wft-geo-db.p.rapidapi.com/v1/geo/cities"

    # WHY:  The minus sign (-) means 'descending'. This ensures the
    #       biggest cities (the ones people usually mean) are first.
    querystring = {
        "namePrefix": city_name, 
        "limit": "5",
        "sort": "-population"
    }

    headers = {
        "X-RapidAPI-Key": api_key,
        "X-RapidAPI-Host": "wft-geo-db.p.rapidapi.com"
    }

    response = requests.get(url, headers=headers, params=querystring, timeout=10)
    response.raise_for_status()
    data = response.json()

    if not data.get("data"):
        return []

    # --- Step 2: Build a LIST of cities ---
    # WHAT: We loop through every city the API sent back.
    # WHY:  The UI will use this list to populate a dropdown menu.
    candidates = []
    
    for city_data in data["data"]:
        # We create a clean "package" for each city
        clean_city = {
            "full_name": f"{city_data['city']}, {city_data['country']}",
            "city": city_data.get("city"),
            "country": city_data.get("country"),
            "country_code": city_data.get("countryCode"),
            "population": city_data.get("population", 0),
            "region": city_data.get("region", "N/A"),
            "latitude": city_data.get("latitude"),
            "longitude": city_data.get("longitude")
        }
        candidates.append(clean_city)

    return candidates

# --- Test Block ---
if __name__ == "__main__":
    print(f"Testing City Candidates for: London\n")
    results = get_city_candidates("London")
    
    # WHAT: Loop and print each candidate.
    # WHY:  To verify that "London, United Kingdom" is now at the top!
    for i, city in enumerate(results, 1):
        print(f"{i}. {city['full_name']} (Pop: {city['population']})")
