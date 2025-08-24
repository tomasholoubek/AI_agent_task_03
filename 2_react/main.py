from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_community.tools.tavily_search import TavilySearchResults
from langchain_community.tools.openweathermap.tool import OpenWeatherMapQueryRun
from langchain_community.utilities.openweathermap import OpenWeatherMapAPIWrapper
from langgraph.prebuilt import create_react_agent
from langchain_core.tools import tool
import sys
import json
import urllib.request
import urllib.parse
from datetime import datetime, date

# Ensure UTF-8 I/O to avoid UnicodeDecodeError on non-UTF terminals
try:
    sys.stdin.reconfigure(encoding="utf-8", errors="replace")
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

load_dotenv()

# Model
llm = ChatOpenAI(model="gpt-4.1-mini", temperature=0.2)

# Tools: generic web search + weather (OpenWeatherMap)
search = TavilySearchResults(max_results=3)
weather = OpenWeatherMapQueryRun(api_wrapper=OpenWeatherMapAPIWrapper())

# Custom tools (no API keys needed)

@tool("convert_currency")
def convert_currency(amount: float, from_currency: str, to_currency: str) -> str:
    """Convert an AMOUNT from FROM_CURRENCY to TO_CURRENCY using live rates (exchangerate.host).
    Example: amount=1000, from_currency="CZK", to_currency="EUR".
    Returns a short textual summary with the converted amount and rate date.
    """
    try:
        params = urllib.parse.urlencode({
            "from": from_currency.upper(),
            "to": to_currency.upper(),
            "amount": amount,
        })
        url = f"https://api.exchangerate.host/convert?{params}"
        with urllib.request.urlopen(url, timeout=10) as resp:
            data = json.load(resp)
        if not data or not data.get("result"):
            return "Nelze získat kurz pro převod měny. Zkus později nebo ověř kódy měn (ISO, např. EUR, USD, CZK)."
        result = float(data["result"])
        rate = data.get("info", {}).get("rate")
        date_str = data.get("date")
        return (
            f"Převod: {amount} {from_currency.upper()} ≈ {result:.2f} {to_currency.upper()}"
            + (f" (kurz {rate:.6f} k datu {date_str})" if rate and date_str else "")
        )
    except Exception as e:
        return f"Chyba při převodu měny: {e}"


_COUNTRY_MAP = {
    # Common destinations (extendable)
    "czechia": "CZ", "czech republic": "CZ", "česko": "CZ", "cesko": "CZ",
    "slovakia": "SK", "slovensko": "SK",
    "germany": "DE", "německo": "DE", "nemecko": "DE",
    "austria": "AT", "rakousko": "AT",
    "italy": "IT", "italsko": "IT",
    "spain": "ES", "španělsko": "ES", "spanelsko": "ES",
    "france": "FR", "francie": "FR",
    "portugal": "PT", "portugalsko": "PT",
    "greece": "GR", "řecko": "GR", "recko": "GR",
    "netherlands": "NL", "nizozemsko": "NL",
    "belgium": "BE", "belgie": "BE",
    "poland": "PL", "polsko": "PL",
    "hungary": "HU", "maďarsko": "HU", "madarsko": "HU",
    "croatia": "HR", "chorvatsko": "HR",
    "slovenia": "SI", "slovinsko": "SI",
    "switzerland": "CH", "švýcarsko": "CH", "svycarsko": "CH",
    "united kingdom": "GB", "uk": "GB", "británie": "GB", "britanie": "GB",
    "united states": "US", "usa": "US", "spojené státy": "US", "spojene staty": "US",
}


def _to_country_code(country: str) -> str:
    if not country:
        return ""
    c = country.strip()
    if len(c) == 2 and c.isalpha():
        return c.upper()
    return _COUNTRY_MAP.get(c.lower(), "")


@tool("check_public_holidays")
def check_public_holidays(country: str, start_date: str, end_date: str) -> str:
    """Return public holidays for COUNTRY within date range [start_date, end_date] (YYYY-MM-DD).
    COUNTRY can be ISO alpha-2 code (e.g., IT, ES) or a common country name in EN/CZ.
    Data source: Nager.Date API. Useful for planning (museum closures, public holidays, crowds).
    """
    try:
        code = _to_country_code(country) or country.upper()
        start = datetime.strptime(start_date, "%Y-%m-%d").date()
        end = datetime.strptime(end_date, "%Y-%m-%d").date()
        if end < start:
            return "Konec období je před začátkem. Uprav data (YYYY-MM-DD)."
        years = {start.year, end.year}
        holidays = []
        for y in sorted(years):
            url = f"https://date.nager.at/api/v3/PublicHolidays/{y}/{code}"
            with urllib.request.urlopen(url, timeout=10) as resp:
                data = json.load(resp)
            for h in data or []:
                try:
                    d = datetime.strptime(h.get("date", ""), "%Y-%m-%d").date()
                except Exception:
                    continue
                if start <= d <= end:
                    holidays.append({
                        "date": d.isoformat(),
                        "localName": h.get("localName"),
                        "name": h.get("name"),
                        "global": h.get("global"),
                    })
        if not holidays:
            return "V zadaném období nejsou evidované státní svátky (nebo je API nenašlo)."
        holidays.sort(key=lambda x: x["date"]) 
        lines = [
            "Státní svátky v období:",
            *[f"- {h['date']}: {h.get('localName') or h.get('name')}" for h in holidays],
            "Pozn.: V tyto dny mohou mít památky/obchody změněnou otevírací dobu.",
        ]
        return "\n".join(lines)
    except urllib.error.HTTPError as e:
        return f"Chyba API (Holidays) {e.code}: {e.reason}. Zkontroluj kód země (např. IT, ES)."
    except Exception as e:
        return f"Chyba při získávání svátků: {e}"


@tool("current_datetime")
def current_datetime() -> str:
    """Return the current local date and time.
    Returns JSON with structure: {"date": YYYY-MM-DD, "datetime": ISO8601, "timestamp": unix_seconds}.
    Use this to resolve relative time phrases (e.g., "today", "tomorrow", "next week").
    """
    try:
        now = datetime.now()
        payload = {
            "date": now.date().isoformat(),
            "datetime": now.isoformat(timespec="seconds"),
            "timestamp": int(now.timestamp()),
        }
        return json.dumps(payload, ensure_ascii=False)
    except Exception as e:
        return f"Chyba při získávání aktuálního data/času: {e}"


tools = [search, weather, convert_currency, check_public_holidays, current_datetime]

# Agent with a customized system prompt for vacation planning
VACATION_PLANNER_PROMPT = (
    "Jsi užitečný agent pro plánování dovolené. "
    "Komunikuj česky. \n\n"
    "Jak funguješ: \n"
    "- Pokud uživatel uvede KDY, KAM a NA JAK DLOUHO, rovnou naplánuj (bez dalších dotazů). \n"
    "- Pokud tyto údaje chybí, nejprve se krátce doptáš jen na to, co chybí. \n"
    "- Pokud jsou uvedena dvě data (OD–DO), sám spočítej délku pobytu a pokračuj bez doptávání. \n"
    "- Můžeš použít: vyhledávání (atrakce/doprava/sezónnost), počasí (OWM), převod měn (rozpočet v místní měně), svátky (zavírací dny), aktuální datum (pro relativní termíny). \n\n"
    "Formát odpovědi (vždy stejný, neměň pořadí ani nadpisy): \n"
    "- 2–4 věty, stručně shrň cíl cesty a rámcový plán. \n"
    "Itinerář: \n"
    "- Den 1: ... \n"
    "- Den 2: ... \n"
    "- Pokračuj podle délky pobytu. Každý den pouze v bodech, konkrétní aktivity a praktické časy/bloky. \n"
    "Počasí: \n"
    "- Stručný přehled očekávaného počasí (teplotní rozmezí, srážky, vítr), doporuč oblečení. \n"
    "Tipy: \n"
    "- 4–8 krátkých bodů (doprava, rezervace/vstupné, lokální jídlo, bezpečnost, etiketa, platební tipy). \n\n"
    "Poznámky: \n"
    "- Buď konkrétní, ale drž se přiměřené délky. \n"
    "- Pokud jsou data neurčitá, uveď varianty."
)

graph = create_react_agent(
    model=llm,
    tools=tools,
    prompt=VACATION_PLANNER_PROMPT,
)

messages = []
while True:
    user_input = input("User: ")
    if user_input.lower() in ["quit", "exit", "q"]:
        print("Goodbye!")
        break
    messages.append(("user", user_input))
    # Invoke the graph with full history and update it with the result
    result = graph.invoke({"messages": messages})
    ai_message = result["messages"][-1]
    print("Assistant:", ai_message.content)
    # Persist the updated message history returned by the graph
    messages = result["messages"]


