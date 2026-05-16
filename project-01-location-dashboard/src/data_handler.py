# === FILE: src/data_handler.py ===
# WHAT: The "Central Brain" of the application.
# WHY:  It coordinates between the different data sources (Weather, News, GeoDB)
#       so the UI doesn't have to manage complex logic.
# HOW:  It imports functions from our other files and combines their 
#       results into one single "Location Report" dictionary.

from src.weather import get_weather
from src.news import get_local_news

def get_full_location_report(selected_city, keywords=""):
    """
    Takes a city dictionary (from our GeoDB candidates) and 
    fetches all remaining data to build a full report.
    Accepts an optional `keywords` string for filtered news search.
    """
    
    # 1. Get the City/Country from the input
    city = selected_city["city"]
    country = selected_city["country"]
    lat = selected_city["latitude"]
    lon = selected_city["longitude"]

    print(f"--- Building Report for {city}, {country} ---")

    # 2. Fetch Weather (using coordinates for precision)
    # WHAT: Instead of searching by name, we use the exact lat/lon 
    #       we got from GeoDB.  
    # WHY:  This is much faster and ensures the weather matches the city!
    try:
        weather_data = get_weather(lat, lon)
    except Exception as e:
        weather_data = {"error": f"Weather unavailable: {e}"}

    # 3. Fetch News
    # WHAT: Unpack the tuple returned by get_local_news.
    # WHY:  get_local_news ALWAYS returns (data, count). We store
    #       them separately so the report dict is clean and flat.
    try:
        news_data, news_count = get_local_news(city, keywords)
    except Exception as e:
        news_data = {"error": f"News unavailable: {e}"}
        news_count = 0

    # 4. Combine everything into one big "Report Card"
    report = {
        "location": selected_city,
        "weather": weather_data,
        "news": news_data,
        "news_count": news_count
    }

    return report

# --- Test Block ---
if __name__ == "__main__":
    # Mocking a city selection as if it came from GeoDB
    mock_city = {
        "city": "London",
        "country": "United Kingdom",
        "population": 8908081,
        "latitude": 51.5074,
        "longitude": -0.1278
    }
    
    report = get_full_location_report(mock_city)
    print("\n--- FINAL COMBINED REPORT ---")
    print(f"Weather: {report['weather']['temperature_c']}°C")
    print(f"News Headlines: {len(report['news'])} found.")
