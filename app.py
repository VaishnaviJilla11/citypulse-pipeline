import os
from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from citypulse import CityPulse, DataValidationError


app = FastAPI(title="CityPulse Pipeline", version="0.1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5176", "http://127.0.0.1:5176"],
    allow_methods=["*"],
    allow_headers=["*"],
)
pulse = CityPulse(os.getenv("CITYPULSE_DATABASE", "citypulse.sqlite3"))


class Observation(BaseModel):
    city: str
    observed_at: str
    temperature_c: float
    humidity_pct: float
    pm25: float
    source: str


@app.get("/health")
def health():
    return {"status": "ok", "source_mode": "local-demo"}


@app.post("/ingest")
def ingest(records: list[Observation]):
    try:
        return pulse.ingest([record.dict() for record in records])
    except DataValidationError as error:
        from fastapi import HTTPException

        raise HTTPException(status_code=422, detail=str(error))


@app.get("/observations")
def observations(city: str = None, limit: int = 100):
    return pulse.list_observations(city=city, limit=min(limit, 1000))


@app.get("/summary")
def summary(city: str = None):
    return pulse.summary(city=city)


@app.get("/", response_class=HTMLResponse)
def dashboard():
    observations = pulse.list_observations(limit=20)
    summary = pulse.summary()
    rows = "".join(
        f"<tr><td>{row['city']}</td><td>{row['observed_at']}</td><td>{row['temperature_c']:.1f}</td><td>{row['pm25']:.1f}</td></tr>"
        for row in observations
    )
    return f"""
    <!doctype html><html><head><title>CityPulse</title>
    <style>body{{font-family:Georgia,serif;margin:40px;background:#eef3ef;color:#18332b}}table{{border-collapse:collapse;width:100%}}th,td{{border-bottom:1px solid #aab9b1;padding:10px;text-align:left}}</style>
    </head><body><h1>CityPulse</h1><p>Observations: {summary['count']} · Freshness: {summary['freshness']}</p>
    <table><thead><tr><th>City</th><th>Observed</th><th>Temperature C</th><th>PM2.5</th></tr></thead><tbody>{rows}</tbody></table>
    </body></html>
    """
