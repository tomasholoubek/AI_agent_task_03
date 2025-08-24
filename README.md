# AI Agent Task 03 – Vacation Planner (LangGraph + LangChain)

This repository contains a simple console-based ReAct agent that helps plan vacations in Czech. The main implementation lives in the `2_react` subfolder.

The agent:
- Plans trips based on when, where, and how long you want to travel.
- Produces a consistent output: short intro, day-by-day bullet itinerary, expected weather, and travel tips.
- Uses tools for web search, weather, currency conversion, public holidays, and current date/time.

## Project layout
- `2_react/` – The vacation planner agent implementation (code and dependencies)
  - `main.py` – The console chat app with the ReAct agent (LangGraph + LangChain)
  - `pyproject.toml` – Dependencies for the subproject (use with `uv`)
  - `.env.example` – Template for required API keys
  - `uv.lock` – Locked dependency versions for reproducible installs
- `.gitignore` – Ignores virtualenvs, logs, cache, and real `.env` files (but keeps `.env.example`)

## Quick start
If you are new to Python, the repository is set up to work well with `uv` (a fast Python package manager).

### 1) Install uv (if you don’t have it)
- macOS/Linux: `curl -LsSf https://astral.sh/uv/install.sh | sh`
- Windows (PowerShell): `powershell -ExecutionPolicy ByPass -c "iwr https://astral.sh/uv/install.ps1 | iex"`

Verify: `uv --version`

### 2) Create a virtual environment (optional but recommended)
From the repository root:
- `uv venv`

### 3) Install dependencies
Install the subproject deps (from root):
- `uv sync --project 2_react`

Or run inside the `2_react/` folder:
- `cd 2_react`
- `uv sync`

### 4) Set environment variables
Create a `.env` file inside `2_react/` (recommended), or export variables in your shell.

Using a .env file (preferred):
- `cp 2_react/.env.example 2_react/.env`
- Fill in the values:
  - `OPENAI_API_KEY` (required)
  - `TAVILY_API_KEY` (recommended for better search)
  - `OPENWEATHERMAP_API_KEY` (required for weather)

Alternatively, export in shell (examples):
- macOS/Linux (bash/zsh):
  - `export OPENAI_API_KEY="sk-..."`
  - `export TAVILY_API_KEY="tvly-..."` (optional)
  - `export OPENWEATHERMAP_API_KEY="owm-..."`
- Windows PowerShell:
  - `setx OPENAI_API_KEY "sk-..."`
  - `setx TAVILY_API_KEY "tvly-..."`
  - `setx OPENWEATHERMAP_API_KEY "owm-..."`
  - Restart your terminal after `setx`.

### 5) Run the app
From the repository root:
- `uv run --project 2_react python 2_react/main.py`

Or from inside `2_react/`:
- `uv run python main.py`

You should see a prompt:
```
User:
```
Type your request, for example:
```
Naplánuj mi 5 dní v Římě v květnu 2026.
```
Quit with: `quit`, `exit`, or `q`.

## Tools used by the agent
- Web search: Tavily Search
- Weather: OpenWeatherMap (via langchain-community)
- Currency conversion: exchangerate.host (no key)
- Public holidays: Nager.Date API (no key)
- Current date/time: local clock helper (no key)

## Logging (ReAct progress)
The app logs the agent's step-by-step progress (tool calls and results):
- Console logging at INFO level by default.
- A file log is written to `2_react/react_agent.log`.
- Control verbosity with env var `REACT_LOG_LEVEL`.
  - `REACT_LOG_LEVEL=DEBUG uv run --project 2_react python 2_react/main.py`
  - `REACT_LOG_LEVEL=INFO uv run --project 2_react python 2_react/main.py`

What you will see:
- `[AI -> TOOL] <tool_name> args=...` when the agent calls a tool.
- `[TOOL RESULT] <tool_name>: ...` with truncated tool output.

## Troubleshooting
- Missing keys: If weather or search fails, check your API keys and that `.env` is in `2_react/` (main.py calls `load_dotenv()` so running from `2_react/` helps).
- Model access: The script uses `gpt-4.1-nano` via `langchain_openai`. Ensure your OpenAI account has access.
- Dependencies: Core ones are `langchain-community`, `langchain-openai`, `langgraph`, `python-dotenv`, plus `pyowm` and `setuptools` (required for the weather tool).

## Notes
- Secrets: Do not commit real API keys. Use `2_react/.env` locally; `.gitignore` already excludes it from version control.
- Single README: All documentation has been consolidated here to avoid duplication.
