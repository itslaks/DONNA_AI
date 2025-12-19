# DONNA AI – OSINT Intelligence Platform

Modern dark + surface web intelligence console with realtime search orchestration,
WebSocket status streaming, and AI-powered report generation.

## Stack Overview

- `Flask` app factory in `app.py` with Socket.IO integration
- REST API under `/api` (`api/routes.py`)
- Background search orchestration with `Redis` + `RQ` (`search_orchestrator.py`)
- Tor management in `tor_manager.py`
- Scraping engine in `scraper.py`
- Data processing in `data_processor.py`
- AI report generation in `ai_provider.py`:
  - **Cloud LLM (Gemini)** – primary provider when configured
  - **Local LLM (Ollama)** – automatic fallback or explicit "Local LLM" mode
  - Heuristic, non-LLM fallback for offline use
- Frontend: `templates/index.html` + `static/css` + `static/js`

## Quick Start

1. **Create a virtualenv and install dependencies**

   ```bash
   python -m venv venv
   # Linux/macOS
   source venv/bin/activate
   # Windows
   # venv\Scripts\activate

   pip install -r requirements.txt
   ```

2. **Run Redis**

   ```bash
   # Example (Linux/macOS, adjust for your environment)
   redis-server
   ```

3. **Start an RQ worker**

   From the project root:

   ```bash
   # Ensure venv is activated
   rq worker donna_searches
   ```

4. **Run the Flask + Socket.IO app**

   ```bash
   export FLASK_APP=app.py  # or set in your shell on Windows
   python app.py
   ```

5. **Open the console**

   Visit `http://localhost:5000` in your browser to use the DONNA AI intelligence console.

## Configuration

Configuration lives in `config.py` and can be overridden via environment variables:

- `REDIS_URL` – Redis connection string (default `redis://localhost:6379/0`)
- `RQ_QUEUE_NAME` – RQ queue name (default `donna_searches`)
- **Cloud LLM (Gemini)**:
  - `GEMINI_API_KEY` – API key for Gemini
  - `GEMINI_MODEL` – Gemini model name (default `gemini-1.5-pro`)
- **Local LLM (Ollama)**:
  - `OLLAMA_ENDPOINT` – Ollama HTTP endpoint (default `http://localhost:11434`)
  - `OLLAMA_MODEL` – model name (default `llama3`)
- `AI_PROVIDER_MODE` – optional default provider mode: `cloud` or `local` (default `cloud`)

## Tests

Basic unit tests live under `tests/` and can be run with:

```bash
pytest
```
