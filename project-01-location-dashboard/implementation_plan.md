# Project 1: Location-Based Insights Dashboard

## What We're Building

A Streamlit dashboard where a user enters a **city name**, and the app fetches three types of data about that location — current **weather**, relevant **local news**, and **cost-of-living** statistics — combines them using Pandas, and displays everything as a clean, interactive location assessment report.

The core idea: you type in "Berlin" and the dashboard tells you what the weather is like, what's happening there in the news, and how expensive it is to live there. This is a genuinely useful tool and a strong portfolio piece.

This project is intentionally designed to teach you how the real world works: external services are unreliable, data is messy, and secrets must never be exposed. Every layer of this project teaches a real engineering discipline.

---

## The 5 Skill Areas This Project Covers

| Skill Area | How It's Practiced |
|---|---|
| Core Python & OOP | Functions for each API call, data validation logic |
| CLI & Environments | Setting up venv, running `streamlit run` from terminal |
| Git & GitHub | Committing daily milestones, writing a real README |
| APIs & Secrets | `requests` library, `.env` file, never hardcoding keys |
| Data & Streamlit | Pandas for combining data, Streamlit for the UI |

---

## Proposed Folder Structure (Minimal)

```
project-01-dashboard/
│
├── .env                  ← Your secret API keys (NEVER commit this)
├── .gitignore            ← Must include .env
├── requirements.txt      ← All dependencies listed here
│
├── app.py                ← Streamlit entry point (UI only)
│
└── src/
    ├── weather.py        ← Fetches & validates weather data for a city
    ├── news.py           ← Fetches & validates local news for a city
    ├── cost_of_living.py ← Fetches & validates cost-of-living data
    └── data_handler.py   ← Combines all data using Pandas
```

**Why this structure?** Each API has its own file. This is the *Single Responsibility Principle* in practice: if the crypto API breaks, you know exactly where to look. `app.py` only handles the UI — it doesn't care *how* the data is fetched, only that it receives a clean DataFrame.

---

## Mental Model: Order of Execution

Think of the data flow like a **pipeline with 3 taps feeding into one tank**:

```
[User types city name in Streamlit]
         │
         ▼
    [app.py] ──► [data_handler.py]
                       │
           ┌───────────┼───────────┐
           ▼           ▼           ▼
     [weather.py]  [news.py]  [cost_of_living.py]
           │           │           │
     [Weather API] [NewsAPI]  [Numbeo/Teleport API]
           └───────────┴───────────┘
                       │
              [Clean combined data]
                       │
                       ▼
            [app.py renders UI]
```

1. **User enters a city** → Streamlit captures the input
2. **`app.py` passes the city name** to `data_handler.py`
3. **`data_handler.py` fans out** — it calls all 3 source files in parallel (conceptually), each receiving the city name
4. **Each source file** calls its API, validates the JSON response, and returns a clean Python dict
5. **`data_handler.py`** assembles all 3 dicts into one unified data structure
6. **`app.py`** receives clean data and renders the Streamlit UI as a location report

---

## APIs to Use (Free Tier)

| Data | API | Key Required? | Why This One |
|---|---|---|---|
| Weather | [Open-Meteo](https://open-meteo.com/) | ❌ No | Start here — zero setup, teaches the core request→JSON flow |
| Local News | [NewsAPI.org](https://newsapi.org/) | ✅ Free key | Simple JSON, free dev tier, supports city-based queries |
| Cost of Living | [Teleport API](https://developers.teleport.org/api/) | ❌ No | Public API with city quality-of-life scores — no key needed |

> **Mentor Note:** We deliberately start with Open-Meteo (no key) and Teleport (no key) first. This lets you master the full `requests` → JSON → Pandas flow with zero friction before you introduce secret management with NewsAPI. Learning one new concept at a time is the fastest path to mastery.

---

## Day-by-Day Milestones (~3 Days)

### Day 1: Foundation & First API Call (No Keys)
- Set up Python virtual environment, install `requests`, `pandas`, `streamlit`
- Initialize Git repo, create `.gitignore` (with `.env` in it) **before** any other files
- Write `weather.py`: call Open-Meteo for a hardcoded city, `print()` the raw JSON to terminal
- Write `cost_of_living.py`: call Teleport API for the same city, `print()` raw JSON
- **Goal:** Feel the full cycle — send request → get JSON back → look at its structure. No UI, just terminal output.

### Day 2: Secrets + News API + Data Layer
- Sign up for NewsAPI.org, get your free key
- Create `.env` file, add your key — **never paste it directly in code**
- Write `news.py`: load key from `.env`, call NewsAPI for a city, return results
- Write `data_handler.py`: call all 3 source files, combine output into a clean Python dict
- **Goal:** Understand why secrets management exists and how Pandas structures messy API data

### Day 3: Streamlit UI + Polish + GitHub
- Write `app.py`: add a text input for city name, call `data_handler`, render results
- Add error handling: what if the city isn't found? What if an API is down?
- Write a proper `README.md` explaining what the project does
- Push to GitHub — your first portfolio project is live
- **Goal:** Ship something real. A working URL you can show anyone.

---

## Failure Modes to Understand (Critical)

These are the things that *will* go wrong and what they teach you:

| Failure | Why It Happens | What You'll Learn |
|---|---|---|
| `KeyError` on API response | The API returned a different JSON structure than expected | Always inspect raw JSON before assuming its shape |
| API rate limit hit (429 error) | Too many requests in a short window | Check HTTP status codes, don't assume `200` |
| `.env` accidentally committed | `.gitignore` was not set up before first commit | Git stages files eagerly — `.gitignore` must come first |
| Streamlit reruns on every interaction | Streamlit re-executes the entire script on any widget change | Learn `@st.cache_data` to avoid hammering APIs on every click |
| API is down / network timeout | External services are unreliable | Wrap calls in `try/except`, display a user-friendly error |

---

## Open Questions for You

Before we write a single line of code, I need you to answer these:

1. **Python version & environment:** Can you open your terminal and run `python --version`? What does it show? This tells me if we need to set anything up before Day 1.
2. **API key:** Are you comfortable signing up for a free NewsAPI.org account? It takes 2 minutes and only requires an email address.
3. **Scope check:** "Real-time analytics" in the project description means: you type a city → click a button → data refreshes. It does **not** mean live-streaming data every second. Does that match your expectation?

---

## Mentor Note: On Everything Being New

You said every area feels new in practice — that is completely normal and actually the **right** state to be in at this stage. Knowing a concept theoretically and doing it with real code are two very different things.

Here is how we will handle it:

- **We will go slower than you think you need to.** Speed is the enemy of understanding.
- **On Day 1, we will write the simplest possible thing** — one file, one API call, print the result. No UI, no database, no complexity. Just: does data come back? What does it look like?
- **I will explain every concept the first time it appears**, even if it seems obvious. You should always feel free to ask "why are we doing it this way?"
- **You will write the code, not copy-paste it.** When we get to coding, I will explain what to write and why, but typing it yourself is non-negotiable for building real intuition.

The goal of Day 1 is not to build a dashboard. The goal is to make one successful API call and understand every single line that made it happen.
