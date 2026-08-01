# Currency Conversion API

A minimal FastAPI service that converts between currencies using live exchange rates, and stores a history of conversions in a local SQLite database.

## Current Features

- `POST /convert` — convert an amount from one currency to another using a live exchange rate, and save the result to conversion history.
- `GET /history` — return the most recent conversions (defaults to the last 20, configurable via `?limit=`).
- `GET /health` — basic health check endpoint.

## How It Works

- Exchange rates are fetched from an external API (base URL configurable, defaults to `https://open.er-api.com/v6/latest`).
- Rates are cached in memory per base currency for a configurable TTL (default 300 seconds) to avoid repeated external calls.
- Converting a currency to itself (e.g. USD → USD) skips the external API call and returns a rate of 1.0.
- Every successful conversion is persisted to a `conversion_history` table (SQLite by default) with the from/to currency, amount, rate, converted amount, and timestamp.
- Requesting an unsupported target currency returns a 400 error.

## Tech Stack

- FastAPI
- SQLAlchemy 2.0 (ORM)
- Pydantic v2 / pydantic-settings for config and validation
- httpx for calling the external exchange rate API
- SQLite (via `DATABASE_URL`) as the default database
- pytest + respx for testing (HTTP calls to the exchange rate API are mocked in tests)

## Configuration

Configuration is loaded from environment variables / a `.env` file (see `.env.example`):

- `DATABASE_URL` — defaults to `sqlite:///./currency.db`
- `EXCHANGE_API_BASE_URL` — defaults to `https://open.er-api.com/v6/latest`
- `EXCHANGE_API_KEY` — optional, sent as `apikey` query param if set
- `RATE_CACHE_TTL_SECONDS` — defaults to 300

## Project Structure

app/
api/conversion.py       # /convert and /history routes
core/database.py        # SQLAlchemy engine/session setup
models/conversion.py    # ConversionHistory table model
schemas/conversion.py   # Pydantic request/response schemas
services/exchange.py    # Exchange rate fetching + in-memory caching
config.py               # Settings loaded from environment/.env
main.py                 # FastAPI app instance and router registration
tests/
test_conversion.py      # Tests for /convert and /history



## Running Locally

1. Install dependencies:
pip install -r requirements.txt


2. Copy `.env.example` to `.env` and adjust values if needed.
3. Run the API:
uvicorn app.main:app --reload


4. Run tests:
pytest



## Not Yet Implemented

- No authentication/authorization on any endpoint.
- No input validation beyond 3-letter currency code length (no check against a real ISO currency list).
- Rate cache is in-memory only (not shared across multiple processes/workers, resets on restart).
- No pagination on `/history` beyond a simple `limit` parameter (no offset/cursor).
- No Dockerfile or deployment configuration.
