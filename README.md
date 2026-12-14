# 🧳 Trip Buddy: API & Tool Integration Lab (Python + LangChain)

> **A hands-on, 30-minute lab that shows how an LLM *decides* to call real APIs, and how your code *runs* them.**

![Python](https://img.shields.io/badge/Python-3.10%2B-blue)
![LangChain](https://img.shields.io/badge/LangChain-1.x-green)
![Streamlit](https://img.shields.io/badge/UI-Streamlit-red)
![Level](https://img.shields.io/badge/Level-Beginner%20to%20Intermediate-orange)

---

## 📖 Table of Contents

1. [Why this lab?](#-why-this-lab)
2. [What you will learn](#-what-you-will-learn)
3. [The use case: Trip Buddy](#-the-use-case-trip-buddy)
4. [How it works (architecture)](#-how-it-works-architecture)
5. [Project structure](#-project-structure)
6. [Prerequisites](#-prerequisites)
7. [Setup](#-setup)
8. [Lab walkthrough (7 steps)](#-lab-walkthrough-7-steps)
9. [Run the interactive app](#-run-the-interactive-app)
10. [Example prompts](#-example-prompts)
11. [Key concepts cheat sheet](#-key-concepts-cheat-sheet)
12. [Best practices](#-best-practices)
13. [Troubleshooting](#-troubleshooting)
14. [Challenges & extensions](#-challenges--extensions)
15. [Facilitator notes](#-facilitator-notes)
16. [Resources](#-resources)

---

## 🎯 Why this lab?

LLMs are great at language but have no live knowledge: they can't tell you today's weather or today's exchange rate, and they can't take actions. **Tool calling** fixes this by letting the model ask your code to fetch facts or do work.

This lab teaches that idea from zero, with a small app you can run on your laptop and *watch* working.

> **Mental model:** the LLM is the **brain**, tools are the **hands**.
> The brain never calls the API itself. It *asks*, and your code does the work.

---

## 🎓 What you will learn

By the end of this lab you will be able to:

- ✅ Call a REST API from plain Python
- ✅ Wrap any Python function as a LangChain **tool** using `@tool`
- ✅ Explain what the model returns when it wants a tool (`tool_calls`)
- ✅ Implement the tool-calling loop **manually**, then let an **agent** do it for you
- ✅ Chain multiple tools to answer one question
- ✅ **Stream** the agent's steps so you can see its reasoning
- ✅ Handle API failures safely and follow tool-design best practices

---

## 🧳 The use case: Trip Buddy

**Trip Buddy** is a travel assistant that answers questions using *live* data:

| Tool | What it does | Source |
|---|---|---|
| `get_weather(city)` | Current temperature, wind, rain | [Open-Meteo](https://open-meteo.com/) API (free, no key) |
| `convert_currency(amount, from, to)` | Live exchange rates | [Frankfurter](https://frankfurter.dev/) API (free, no key) |
| `split_budget(total, days)` | Per-day budget | Local Python (no API) |

A single question like:

> *"I'm flying to Tokyo with ₹50,000 for 5 days. What's the weather and how many yen is that per day?"*

makes the agent use **all three tools**, in the order it chooses, then write one friendly answer.

---

## 🏗 How it works (architecture)

```mermaid
sequenceDiagram
    participant U as User
    participant A as Agent (LangChain)
    participant L as LLM
    participant T as Tools (your Python)
    participant API as External APIs

    U->>A: "Weather in Tokyo + convert my budget?"
    A->>L: Question + list of available tools
    L-->>A: Request: call get_weather("Tokyo")
    A->>T: Run get_weather("Tokyo")
    T->>API: HTTP request (Open-Meteo)
    API-->>T: JSON response
    T-->>A: "Tokyo: 11°C, wind 9 km/h..."
    A->>L: Here is the tool result
    L-->>A: Request: call convert_currency(...)
    Note over A,L: Loop repeats until the model has enough info
    L-->>A: Final answer in plain language
    A-->>U: Friendly response
```

**The agent loop in one line:**

```
User ─► LLM ─► "call tool X" ─► YOUR code runs it ─► result ─► LLM ─► (repeat or answer)
```

---

## 📁 Project structure

```
langchain-tool-lab/
├── lab.ipynb          # 👈 Start here: guided, step-by-step notebook
├── app.py             # Interactive Streamlit chat UI with live tool trace
├── agent.py           # Builds the agent (shared by notebook and app)
├── tools.py           # The three tools (@tool functions)
├── requirements.txt   # Python dependencies
├── .env.example       # Template for your API key / model choice
├── .gitignore         # Keeps your .env (secrets) out of Git
└── README.md          # You are here
```

---

## ✅ Prerequisites

- **Python 3.10 or newer** (`python --version`)
- **An LLM API key** from *one* provider: Anthropic, OpenAI, or Azure OpenAI
- Basic Python knowledge (functions, dictionaries). No AI background needed.
- Internet access (the weather and currency APIs are called live)

---

## ⚙️ Setup

### 1. Clone the repo

```bash
git clone https://github.com/saravananganesan91/API-ToolIntegrationLab.git
cd API-ToolIntegrationLab
```

### 2. Create a virtual environment

**Windows (PowerShell / CMD)**
```bash
python -m venv .venv
.venv\Scripts\activate
```

**macOS / Linux**
```bash
python -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure your model

Copy the template and add your key:

```bash
# Windows
copy .env.example .env
# macOS / Linux
cp .env.example .env
```

Edit `.env` and keep **one** provider block:

```env
# Option A: Anthropic
LLM_MODEL=anthropic:claude-sonnet-4-5
ANTHROPIC_API_KEY=your-key-here

# Option B: OpenAI
# LLM_MODEL=openai:gpt-4o-mini
# OPENAI_API_KEY=your-key-here
```

> 🔒 `.env` is listed in `.gitignore`. **Never commit your API keys.**

> ☁️ **Using Azure OpenAI?** Set `LLM_MODEL=azure_openai:<your-deployment-name>` and add the usual `AZURE_OPENAI_API_KEY`, `AZURE_OPENAI_ENDPOINT` and `OPENAI_API_VERSION` variables.

### 5. Launch

```bash
jupyter notebook lab.ipynb     # guided lab
streamlit run app.py           # interactive demo
```

---

## 🧪 Lab walkthrough (7 steps)

Open `lab.ipynb` and run the cells in order. Each step has a ✅ checkpoint.

### Step 1: A plain API call (no AI yet)
Call Open-Meteo with `httpx`: city → coordinates → weather.
**Why:** this is the *capability* we want the AI to gain. Understand it before wrapping it.

### Step 2: Wrap it as a tool
Use the `@tool` decorator. The function's **docstring and type hints** become the instructions the model reads.
**Try it:** replace a docstring with something vague like *"does stuff"* and watch the model struggle in Step 3.

### Step 3: Let the model choose a tool
`llm.bind_tools(...)` tells the model which tools exist. The model **does not run** anything. It returns a structured request:

```python
{'name': 'get_weather', 'args': {'city': 'Paris'}}
```

### Step 4: Close the loop manually
You execute the requested tool, wrap the result in a `ToolMessage`, send it back, and the model writes the final answer. This is exactly what frameworks automate, so seeing it once demystifies agents.

### Step 5: Let the agent run the loop
`create_agent(model, tools, system_prompt=...)` repeats Step 4 automatically and can chain several tools for one question.

### Step 6: Watch it think (streaming)
`agent.stream(..., stream_mode="updates")` yields each step (model → tool → model), so you can print every decision as it happens.

### Step 7: Errors and safety
Unknown city? Invalid currency? Tools return readable error strings so the model can recover instead of crashing.

---

## 🖥 Run the interactive app

```bash
streamlit run app.py
```

Open the URL shown (usually `http://localhost:8501`). You get:

- 💬 A chat box for natural-language questions
- 🔧 A **live trace** of each tool the model picked, the arguments, and what the API returned
- 📌 One-click example prompts in the sidebar
- 🔀 A toggle to hide the trace once your audience gets it

The trace panel is the best teaching tool in the repo: use it to *show*, not tell, how agents work.

---

## 💬 Example prompts

| Prompt | Tools expected |
|---|---|
| "Is it raining in London right now?" | `get_weather` |
| "Convert 200 USD to INR and EUR." | `convert_currency` ×2 |
| "I have ₹50,000 for 5 days in Tokyo. Weather, and yen per day?" | `convert_currency`, `split_budget`, `get_weather` |
| "What's 3 days of budget on ₹30,000?" | `split_budget` |
| "Who won the cricket match yesterday?" | *none*: no tool exists, so watch how the agent responds |

The last one is deliberate: it shows an agent's limits are defined by its tools.

---

## 📚 Key concepts cheat sheet

| Term | Plain-English meaning |
|---|---|
| **Tool** | A Python function the model is allowed to request |
| **Tool calling** | The model outputs a structured request to run a tool |
| **`@tool` docstring** | The description the model reads to decide *when* to use it |
| **`ToolMessage`** | How you hand a tool's result back to the model |
| **Agent** | A loop: model ➜ tool ➜ model ➜ … until it can answer |
| **Streaming** | Receiving the agent's steps live instead of waiting for the end |
| **System prompt** | Standing instructions that shape the agent's behavior |

---

## 🛡 Best practices

- **Write clear docstrings and typed arguments.** They are prompts.
- **Set timeouts** on every HTTP call (`TIMEOUT = 10.0` in `tools.py`).
- **Return readable errors** instead of raising, so the model can adapt.
- **Keep secrets out of prompts and tool arguments.** Load them from `.env`.
- **Keep tools small and single-purpose.** The model chooses better.
- **Require human approval for tools that change things** (sending email, spending money, deleting data).
- **Log tool calls** in production for debugging and audit.

---

## 🩺 Troubleshooting

| Problem | Fix |
|---|---|
| `AuthenticationError` / 401 | Check the key in `.env` matches your `LLM_MODEL` provider |
| `ModuleNotFoundError` | Activate the venv, then `pip install -r requirements.txt` |
| Model not found | Check the model name in `LLM_MODEL` is available to your account |
| `.env` changes ignored | Restart the kernel / Streamlit; `.env` loads at startup |
| Weather says city not found | Try a different spelling or add the country |
| Currency lookup failed | Use 3-letter ISO codes (INR, USD, JPY, EUR) |
| `git push`: *Repository not found* | Create the repo on GitHub first, then `git remote set-url origin <url>` |
| Streamlit shows blank page | Hard refresh, or check the terminal for a Python traceback |

---

## 🚀 Challenges & extensions

**Beginner**
1. Add a `get_local_time(city)` tool.
2. Change the system prompt so Trip Buddy answers in Tamil or Hindi.

**Intermediate**

3. Plug in any public API of your choice (news, cricket scores, stock prices) as a new tool.
4. Add **conversation memory** so follow-ups like "and in Paris?" work.
5. Add input validation with a Pydantic `args_schema`.

**Advanced**

6. Add a **human-in-the-loop** approval step before any "booking" tool runs.
7. Expose your tools through an **MCP server** and consume them from the agent.
8. Deploy the Streamlit app to Azure Container Apps.

---

## 🎤 Facilitator notes

Running this as a workshop? Suggested flow for a 45-minute session:

| Time | Activity |
|---|---|
| 0-5 min | Brain-and-hands analogy, show the sequence diagram |
| 5-10 min | Live demo of `app.py` with the Tokyo prompt, narrate the trace |
| 10-30 min | Attendees run `lab.ipynb` Steps 1-5 |
| 30-38 min | Docstring experiment (Step 2) and the "no tool exists" prompt |
| 38-45 min | Challenges, Q&A |

**Tips**
- Share your API key setup instructions **before** the session; key issues eat the most time.
- Have a backup: run the notebook yourself on screen if a few attendees' networks block the APIs.
- Pause after Step 4. Once the manual loop clicks, everything else is easy.

---

## 🔗 Resources

- [LangChain documentation](https://docs.langchain.com/)
- [Tool calling concepts](https://docs.langchain.com/oss/python/langchain/tools)
- [Open-Meteo API docs](https://open-meteo.com/en/docs)
- [Frankfurter API docs](https://frankfurter.dev/)
- [Streamlit documentation](https://docs.streamlit.io/)

---

## 🤝 Contributing

Found a bug or have an idea for a new tool? Open an issue or a pull request. New tool ideas are very welcome.

## 📄 License

Released under the MIT License. Feel free to reuse this lab for your own workshops and community events.

---

<p align="center">Built for the community. If this helped you, give the repo a ⭐</p>
