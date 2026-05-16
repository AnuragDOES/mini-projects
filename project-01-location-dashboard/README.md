# 📍 Location Insights Dashboard

A portfolio-ready, data aggregation dashboard built with **Streamlit** and **Python**. Search any city in the world and get real-time weather conditions, population metadata, and live news articles — all in one clean interface.

---

## ✨ Features

- 🏙️ **Smart City Search** — Powered by the GeoDB API. Returns up to 5 candidates sorted by population, solving the "London, UK vs. London, Canada" ambiguity problem.
- 🌡️ **Real-Time Weather** — Fetches current temperature and wind speed via the Open-Meteo API (no API key required).
- 📰 **Live News** — Fetches the top 5 articles for the selected city via NewsAPI.
- 🔎 **Keyword Filtering** — Type space-separated keywords to narrow news to a specific topic. The query is built with boolean AND logic (e.g., `bitcoin crash` → `London AND bitcoin AND crash`).
- 📊 **Document Count** — Displays the total number of matching articles found in the NewsAPI index for full search context.
- ⚡ **Caching** — All API calls are decorated with `@st.cache_data`. Repeat searches are served instantly without burning API rate limits.

---

## 🏗️ Architecture

The app follows a strict **separation of concerns**. The UI (`app.py`) never calls an API directly — it delegates everything to the data layer.

```
User Input (app.py)
      │
      ├─── City Search ──────────► src/geodb.py       → GeoDB (RapidAPI)
      │
      └─── Get Full Report ──────► src/data_handler.py (orchestrator)
                                          │
                                          ├──► src/weather.py  → Open-Meteo API
                                          └──► src/news.py     → NewsAPI
```

### File Breakdown

| File | Role |
|---|---|
| `app.py` | Streamlit UI — Stage 1 (search) and Stage 2 (report rendering) |
| `src/geodb.py` | Fetches city candidates with lat/lon from GeoDB via RapidAPI |
| `src/weather.py` | Fetches current weather using coordinates from Open-Meteo |
| `src/news.py` | Fetches top 5 news articles with optional keyword filtering via NewsAPI |
| `src/data_handler.py` | Orchestrates weather + news into a single unified report dict |

---

## ⚙️ Setup & Installation

### 1. Clone the repository

```bash
git clone <your-repo-url>
cd project-01-location-dashboard
```

### 2. Create and activate a virtual environment

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS / Linux
python -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure API Keys

Create a `.env` file in the project root:

```
RAPIDAPI_KEY=your_rapidapi_key_here
NEWS_API_KEY=your_newsapi_key_here
```

> **Where to get the keys:**
> - `RAPIDAPI_KEY` — Sign up at [rapidapi.com](https://rapidapi.com) and subscribe to the **GeoDB Cities** API (free tier available).
> - `NEWS_API_KEY` — Sign up at [newsapi.org](https://newsapi.org) (free developer tier available).
> - **Open-Meteo** requires no API key.

> ⚠️ **Never commit your `.env` file.** It is already included in `.gitignore`.

### 5. Run the app

```bash
streamlit run app.py
```

The app will open automatically at `http://localhost:8501`.

---

## 🚀 Usage

1. **Enter a city name** in the search box (e.g., `Tokyo`, `Berlin`, `Mumbai`).
2. **Select the correct city** from the dropdown. Results are sorted by population so the most likely match appears first.
3. *(Optional)* **Type keywords** to filter news by topic. Space-separated words are automatically joined with `AND` logic.
4. Click **"Get Full Report 🔍"** to fetch and display:
   - Current temperature and wind speed
   - City population and coordinates
   - Top 5 news articles with clickable links
   - Total document count from the NewsAPI index

---

## 🛠️ Tech Stack

| Technology | Purpose |
|---|---|
| [Streamlit](https://streamlit.io/) | Interactive web UI framework |
| [Open-Meteo](https://open-meteo.com/) | Free weather API (no key needed) |
| [GeoDB Cities](https://rapidapi.com/wirefreethought/api/geodb-cities) | City search and geocoding |
| [NewsAPI](https://newsapi.org/) | Live news article search |
| [python-dotenv](https://pypi.org/project/python-dotenv/) | Secure API key management |
| [requests](https://pypi.org/project/requests/) | HTTP client for API calls |

---

## 📁 Project Structure

```
project-01-location-dashboard/
│
├── app.py                  # Main Streamlit application entry point
├── requirements.txt        # Python dependencies
├── .env                    # API keys (not committed to Git)
├── .gitignore
│
└── src/
    ├── geodb.py            # City search module (GeoDB / RapidAPI)
    ├── weather.py          # Weather module (Open-Meteo)
    ├── news.py             # News module (NewsAPI) with keyword support
    └── data_handler.py     # Report orchestrator
```

---

## 📌 Notes

- The NewsAPI free tier only returns articles from the last 30 days and may throttle requests.
- The GeoDB free tier has rate limits (1 request/second). The `@st.cache_data` decorator prevents hitting this limit during normal use.
- The `pandas` dependency is listed in `requirements.txt` for future data expansion but is not yet used in the current version.
