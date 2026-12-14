# 🧳 Trip Buddy: API & Tool Integration Lab (Python + LangChain)

A hands-on lab that shows how an LLM **decides** to call real APIs, and how your code **runs** them.

| Step | What | Where |
|---|---|---|
| 1 | Plain API call | `lab.ipynb` |
| 2 | Wrap as a `@tool` | `tools.py` |
| 3-4 | Tool calling, manual loop | `lab.ipynb` |
| 5-6 | Agent + streaming | `agent.py`, `lab.ipynb` |
| 7 | Errors & safety | `lab.ipynb` |
| Demo | Interactive chat UI with live tool trace | `app.py` |

## Run it
```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env        # add your API key
jupyter notebook lab.ipynb  # guided lab
streamlit run app.py        # interactive demo
```

Weather (Open-Meteo) and currency (Frankfurter) APIs are free and need no key. Only the LLM needs one.

## Try asking
- "I'm flying to Tokyo with ₹50,000 for 5 days. Weather there, and how many yen per day?"
- "Is it raining in London? Do I need an umbrella?"

## Core idea
```
User ─► LLM ─► "call get_weather(Tokyo)" ─► YOUR code runs API ─► result ─► LLM ─► answer
```
