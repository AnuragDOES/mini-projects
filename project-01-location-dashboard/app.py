# === FILE: app.py ===
# WHAT: The entry point for the Streamlit UI.
# WHY:  This file ONLY handles the interface — it never calls APIs directly.
#       It delegates all data fetching to data_handler.py and geodb.py.
# HOW:  Streamlit re-runs this entire script from top to bottom every time
#       the user interacts with the page. Keep that in mind.

import streamlit as st
from src.geodb import get_city_candidates
from src.data_handler import get_full_location_report

# WHAT: Sets the browser tab title and page layout.
# WHY:  "wide" layout gives us more horizontal space for displaying data.
st.set_page_config(page_title="Location Insights Dashboard", layout="wide")

# WHAT: The main heading shown at the top of the page.
st.title("📍 Location Insights Dashboard")
st.caption("Search any city to get real-time weather and local news.")


# --- STAGE 1: Search & Selection ---

# WHAT: Create a text input field for the city name.
# WHY:  This is the starting point of the user journey.
city_input = st.text_input("Enter a city name (e.g., London, Tokyo, Berlin):")

if city_input:
    # WHAT: Call GeoDB to find up to 5 matching cities.
    # WHY:  Prevents "Ambiguous City" errors (e.g., London, UK vs London, Canada).
    # HOW:  We pass the user's string to our geodb.py function.
    with st.spinner(f"Searching for '{city_input}'..."):
        candidates = get_city_candidates(city_input)

    if not candidates:
        st.warning("No cities found.")
    # If the API key is missing, geodb.py returns a dictionary {"error": "..."}
    elif isinstance(candidates, dict) and "error" in candidates:    
        st.error(f"Error fetching cities: {candidates['error']}")
    else:
        # WHAT: Create a dropdown (selectbox) for the user to pick the exact city.
        # WHY:  Ensures the rest of the app uses the exact Lat/Lon for the RIGHT city.
        # HOW:  We use a "lambda" function in format_func to show a nice name in the list.
        selected_city = st.selectbox(
            "Select the correct location:",
            options=candidates,
            format_func=lambda c: f"{c['full_name']} (Pop: {c['population']:,})"
        )
        
        # WHAT: A text input for optional news search keywords.
        # WHY:  Lets the user narrow the news to a specific topic (e.g., "bitcoin").
        # HOW:  We use an empty string default — if nothing is typed, news.py
        #       will search by city name only (no keywords added).
        keywords_input = st.text_input(
            "🔎 Filter news by keywords (optional, space-separated):",
            placeholder="e.g. bitcoin crash climate"
        )

        # --- STAGE 2: Fetch & Report ---

        # WHAT: A button the user must click to trigger the expensive API calls.
        # WHY:  Streamlit reruns the entire script on EVERY interaction (typing,
        #       clicking, scrolling). Without a button, get_full_location_report()
        #       would fire on every keypress in the city input box — burning API
        #       rate limits instantly. The button gives us deliberate control.
        # HOW:  st.button() returns True only on the exact rerun triggered by
        #       clicking it, and False on all other reruns.
        if st.button("Get Full Report 🔍", type="primary"):

            # WHAT: Call data_handler to fetch weather + news for the chosen city.
            # WHY:  We wrap it in a spinner so the user gets visual feedback
            #       during the network calls (which can take 1-3 seconds).
            with st.spinner(f"Fetching data for {selected_city['full_name']}..."):
                report = get_full_location_report(selected_city, keywords_input)

            # WHAT: Save the report into Streamlit's session_state dictionary.
            # WHY:  This is the KEY fix for Streamlit's biggest gotcha. When the
            #       user interacts with anything on the page AFTER clicking the
            #       button, Streamlit reruns the script from scratch. Without
            #       session_state, the `report` variable would be wiped and the
            #       results would vanish. session_state persists across reruns.
            # HOW:  st.session_state is a dict-like object tied to the browser tab.
            st.session_state["report"] = report

        # WHAT: Check if a report exists in session state to render the dashboard.
        # WHY:  We separate the "Data Fetching" (Step A) from "Data Rendering" (Step B).
        if "report" in st.session_state:
            report = st.session_state["report"]
            loc = report["location"]
            
            st.divider()
            st.header(f"📊 Insights for {loc['full_name']}")
            
            # WHAT: Create two side-by-side columns with a 1:2 width ratio.
            # WHY:  Weather is concise (needs less space), News is verbose (needs more space).
            # HOW:  st.columns returns a list of column objects we can "use" via "with".
            col1, col2 = st.columns([1, 2])

            with col1:
                st.subheader("🌡️ Weather & Info")
                
                weather = report["weather"]
                # WHAT: Check if the weather fetch failed before rendering.
                if "error" in weather:
                    st.error(weather["error"])
                else:
                    # WHAT: Use st.metric for a "Dashboard" look.
                    st.metric("Temperature", f"{weather['temperature_c']}°C")
                    st.write(f"💨 Wind: {weather['wind_speed_kmh']} km/h")
                    st.divider()
                
                st.write(f"👥 Population: {loc['population']:,}")
                st.caption(f"📍 {loc['latitude']}, {loc['longitude']}")

            with col2:
                st.subheader("📰 Local News")

                # WHAT: Show the total documents found count from NewsAPI.
                # WHY:  Gives the user a sense of scale — "Showing 5 of 8,432 results".
                news_count = report.get("news_count", 0)
                st.metric("Total documents found", f"{news_count:,}")
                st.caption(f"Showing top 5 results for: **{selected_city['city']}{' AND ' + keywords_input if keywords_input.strip() else ''}**")
                st.divider()

                news_list = report["news"]
                # WHAT: Handle error dictionaries or empty lists.
                if isinstance(news_list, dict) and "error" in news_list:
                    st.error(news_list["error"])
                elif not news_list:
                    st.info("No recent news found for this city.")
                else:
                    # WHAT: Loop through each article and create a card-like container.
                    for article in news_list:
                        st.markdown(f"### [{article['title']}]({article['url']})")
                        st.write(article['description'] if article['description'] else "No description available.")
                        st.divider()
