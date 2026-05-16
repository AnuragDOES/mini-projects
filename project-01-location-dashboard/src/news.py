# === FILE: src/news.py ===
# WHAT: Fetches recent news articles for a specific city.
# WHY:  Adds a "Live" feel to the dashboard. It shows what's 
#       actually happening in that location right now.
# HOW:  Uses NewsAPI.org with a secret key loaded from .env.

import os
import requests
from dotenv import load_dotenv
import streamlit as st

load_dotenv()

@st.cache_data
def get_local_news(city_name, keywords=""):
    """Fetches top 5 news articles for a city, filtered by optional keywords."""

    api_key = os.getenv("NEWS_API_KEY")
    if not api_key:
        # WHAT: Return a tuple even on error.
        # WHY:  data_handler.py always does: news_data, count = get_local_news(...)
        #       If we returned a plain dict here (not a tuple), Python would try
        #       to unpack the dict's KEYS as the two values — causing a crash.
        #       Every return path MUST return the same shape: (data, int).
        return {"error": "NEWS_API_KEY not found in .env"}, 0

    url = "https://newsapi.org/v2/everything"

    # WHAT: Build the query string from city + optional keywords.
    # WHY:  NewsAPI's 'q' param supports boolean AND/OR logic.
    #       We split the keyword string by spaces and join with " AND "
    #       so "bitcoin crash" becomes "bitcoin AND crash".
    # HOW:  If no keywords are provided, we search by city name only.
    if keywords.strip():
        keyword_list = keywords.strip().split()
        q_string = " AND ".join(keyword_list)
        query = f"{city_name} AND {q_string}"
    else:
        query = city_name

    params = {
        "q": query,
        "pageSize": 5,
        "apiKey": api_key,
        "language": "en",
        "sortBy": "relevance"
    }

    try:
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()
    except requests.exceptions.RequestException as e:
        return {"error": f"News API request failed: {str(e)}"}, 0

    if not data.get("articles"):
        return [], 0

    # WHAT: Capture totalResults BEFORE we slice the article list.
    # WHY:  NewsAPI tells us how many articles exist in their index for
    #       our query. We only display 5 (pageSize), but showing the user
    #       "Found 8,432 results" gives context on how broad the topic is.
    total_results = data.get("totalResults", 0)

    articles = []
    for art in data["articles"]:
        articles.append({
            "title": art.get("title"),
            "source": art.get("source", {}).get("name"),
            "url": art.get("url"),
            "description": art.get("description")
        })

    return articles, total_results


# --- Test Block ---
if __name__ == "__main__":
    print(f"Testing News API for: London, keywords: bitcoin\n")
    news, count = get_local_news("London", "bitcoin")
    print(f"Total results in index: {count}")
    print(f"Showing: {len(news)} articles.\n")
    
    if isinstance(news, dict) and "error" in news:
        print(f"API Error: {news['error']}")
    else:
        for i, article in enumerate(news, 1):
            print(f"{i}. {article['title']} (Source: {article['source']})")

