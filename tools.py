"""
Trip Buddy tools  -  the "hands" of our AI agent.

Each function is a normal Python function. The @tool decorator turns it into
something an LLM can *choose* to call. The docstring is IMPORTANT: it is what
the model reads to decide when and how to use the tool.
"""
import httpx
from langchain.tools import tool

TIMEOUT = 10.0


@tool
def get_weather(city: str) -> str:
    """Get the current weather for a city (temperature in °C, wind, conditions).
    Use this whenever the user asks about weather or what to pack."""
    # Step A: turn the city name into coordinates (Open-Meteo geocoding API, no key needed)
    geo = httpx.get(
        "https://geocoding-api.open-meteo.com/v1/search",
        params={"name": city, "count": 1},
        timeout=TIMEOUT,
    ).json()
    if not geo.get("results"):
        return f"Could not find a city called '{city}'."
    place = geo["results"][0]

    # Step B: ask for the weather at those coordinates
    wx = httpx.get(
        "https://api.open-meteo.com/v1/forecast",
        params={
            "latitude": place["latitude"],
            "longitude": place["longitude"],
            "current": "temperature_2m,wind_speed_10m,precipitation",
        },
        timeout=TIMEOUT,
    ).json()["current"]

    return (
        f"{place['name']}, {place.get('country', '')}: "
        f"{wx['temperature_2m']}°C, wind {wx['wind_speed_10m']} km/h, "
        f"precipitation {wx['precipitation']} mm."
    )


@tool
def convert_currency(amount: float, from_currency: str, to_currency: str) -> str:
    """Convert an amount of money between currencies using live rates.
    Currencies must be 3-letter ISO codes such as INR, USD, JPY, EUR."""
    r = httpx.get(
        "https://api.frankfurter.dev/v1/latest",
        params={
            "amount": amount,
            "from": from_currency.upper(),
            "to": to_currency.upper(),
        },
        timeout=TIMEOUT,
    )
    if r.status_code != 200:
        return f"Currency lookup failed: {r.text}"
    data = r.json()
    converted = data["rates"][to_currency.upper()]
    return f"{amount} {from_currency.upper()} = {converted} {to_currency.upper()} (rates dated {data['date']})."


@tool
def split_budget(total: float, days: int) -> str:
    """Split a total travel budget evenly across a number of days.
    A purely local tool: no API call, just Python logic."""
    if days <= 0:
        return "Days must be at least 1."
    return f"{total:,.2f} over {days} days is {total / days:,.2f} per day."


ALL_TOOLS = [get_weather, convert_currency, split_budget]
