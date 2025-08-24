# Vacation Planner (LangGraph + LangChain)

This is a simple ReAct agent that plans vacations in Czech. It uses:
- OpenAI chat model
- Tavily web search tool
- OpenWeatherMap weather tool
- Currency conversion tool (exchangerate.host, no API key)
- Public holidays checker (Nager.Date API, no API key)
- Current date/time tool (no API key)

The agent asks for missing info (when, where, and how long), then outputs a day-by-day itinerary, expected weather, and tips. It runs as a console chat loop.

## Prerequisites
- Python 3.12+
- API keys:
  - OPENAI_API_KEY (required)
  - TAVILY_API_KEY (recommended for quality search)
  - OPENWEATHERMAP_API_KEY (required for weather)

You can create a `.env` file in this folder (see `.env.example`).

## Quick start with uv
uv is a fast Python package manager. If you don’t have it yet, install it:

- macOS/Linux:
  - curl: `curl -LsSf https://astral.sh/uv/install.sh | sh`
- Windows (PowerShell):
  - `powershell -ExecutionPolicy ByPass -c "iwr https://astral.sh/uv/install.ps1 | iex"`

Verify installation:
```
uv --version
```

### 1) Create a virtual environment
From the project root or this folder:
```
uv venv
```

### 2) Install dependencies
If you’re in the project root, pass the subfolder path; or run inside this `2_react` folder.
```
# from inside 2_react/
uv sync

# or from project root
uv sync --project 2_react
```
This uses `pyproject.toml` (and `uv.lock` if present) to install exact versions.

### 3) Set environment variables
Create a `.env` file in this `2_react` folder (recommended) or export vars in your shell.

Using .env file (preferred):
- Copy `.env.example` to `.env`
- Fill in your keys

Alternatively, export in shell:
- macOS/Linux (bash/zsh):
```
export OPENAI_API_KEY="sk-..."
export TAVILY_API_KEY="tvly-..."   # optional but recommended
export OPENWEATHERMAP_API_KEY="owm-..."
```
- Windows PowerShell:
```
setx OPENAI_API_KEY "sk-..."
setx TAVILY_API_KEY "tvly-..."
setx OPENWEATHERMAP_API_KEY "owm-..."
```
Restart your terminal after `setx` on Windows.

### 4) Run the app
From the `2_react` folder:
```
uv run python main.py
```
Or from project root:
```
uv run --project 2_react python 2_react/main.py
```
You should see a prompt like:
```
User:
```
Type your request, e.g.:
```
Naplánuj mi 5 dní v Římě v květnu 2026.
```
Quit with: `quit`, `exit`, or `q`.

## Notes and troubleshooting
- Missing keys: If weather or search fails, check your API keys and that `.env` is in `2_react/` (main.py calls `load_dotenv()` for the current working directory). You can also run from the `2_react` directory so `.env` is picked up.
- Model: The script uses `gpt-4.1-nano` via `langchain_openai`. Ensure your OpenAI account has access.
- Graph image: After start, `graph.png` is created in this folder.
- Dependencies: Trimmed to essentials: langchain-community, langchain-openai, langgraph, python-dotenv, pyowm (for weather), and setuptools (needed by pyowm). After pulling changes, run `uv sync`.
