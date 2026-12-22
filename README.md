# CityPulse

CityPulse is a local-first environmental data pipeline and dashboard. It ingests weather and air-quality observations, validates measurements, removes duplicates, stores rows in SQLite, and exposes summary and trend data through FastAPI.

## Features

- Schema and range validation
- Duplicate ingestion protection
- Source and observation timestamps
- Freshness/staleness reporting
- City filtering
- HTML dashboard
- JSON API
- Automated pipeline tests

## Stack

- Python 3.9+
- FastAPI
- SQLite
- Uvicorn

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -e ".[dev]"
uvicorn app:app --reload
```

Open:

- Dashboard: http://127.0.0.1:8000/
- API docs: http://127.0.0.1:8000/docs
- Summary: http://127.0.0.1:8000/summary

## Test

```bash
python3 -m unittest discover -s tests -v
```

## Demo

The project does not require a paid API. Real providers can be adapters around the existing `validate()` and `ingest()` pipeline, but the demo mode makes the repository reproducible offline.

## Limitations

- SQLite is used for local demonstration and is not a distributed data warehouse.
- The default dashboard is intentionally compact rather than a production visualization system.
