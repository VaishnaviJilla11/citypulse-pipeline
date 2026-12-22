import sqlite3
from datetime import datetime, timedelta


REQUIRED_FIELDS = {"city", "observed_at", "temperature_c", "humidity_pct", "pm25", "source"}


class DataValidationError(Exception):
    pass


class CityPulse:
    def __init__(self, database="citypulse.sqlite3"):
        self.database = database
        self._initialize()

    def _connect(self):
        connection = sqlite3.connect(self.database)
        connection.row_factory = sqlite3.Row
        return connection

    def _initialize(self):
        with self._connect() as connection:
            connection.execute("""
                CREATE TABLE IF NOT EXISTS observations (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    city TEXT NOT NULL,
                    observed_at TEXT NOT NULL,
                    temperature_c REAL NOT NULL,
                    humidity_pct REAL NOT NULL,
                    pm25 REAL NOT NULL,
                    source TEXT NOT NULL,
                    UNIQUE(city, observed_at, source)
                )
            """)

    def validate(self, record):
        missing = REQUIRED_FIELDS.difference(record)
        if missing:
            raise DataValidationError("Missing fields: " + ", ".join(sorted(missing)))
        if not -20 <= record["temperature_c"] <= 55:
            raise DataValidationError("temperature_c outside valid range")
        if not 0 <= record["humidity_pct"] <= 100:
            raise DataValidationError("humidity_pct outside valid range")
        if record["pm25"] < 0:
            raise DataValidationError("pm25 cannot be negative")
        return record

    def ingest(self, records):
        accepted = 0
        rejected = 0
        with self._connect() as connection:
            for record in records:
                try:
                    record = self.validate(record)
                    connection.execute(
                        """
                        INSERT OR IGNORE INTO observations
                        (city, observed_at, temperature_c, humidity_pct, pm25, source)
                        VALUES (?, ?, ?, ?, ?, ?)
                        """,
                        (
                            record["city"], record["observed_at"], record["temperature_c"],
                            record["humidity_pct"], record["pm25"], record["source"],
                        ),
                    )
                    accepted += connection.execute("SELECT changes()").fetchone()[0]
                except (DataValidationError, TypeError):
                    rejected += 1
        return {"accepted": accepted, "rejected": rejected}

    def list_observations(self, city=None, limit=100):
        with self._connect() as connection:
            if city:
                rows = connection.execute(
                    "SELECT * FROM observations WHERE city = ? ORDER BY observed_at DESC LIMIT ?",
                    (city, limit),
                ).fetchall()
            else:
                rows = connection.execute(
                    "SELECT * FROM observations ORDER BY observed_at DESC LIMIT ?", (limit,)
                ).fetchall()
        return [dict(row) for row in rows]

    def summary(self, city=None):
        observations = self.list_observations(city=city, limit=1000)
        if not observations:
            return {"count": 0, "latest_observed_at": None, "average_temperature_c": None,
                    "average_humidity_pct": None, "average_pm25": None, "freshness": "no-data"}

        latest = observations[0]["observed_at"]
        latest_time = datetime.fromisoformat(latest.replace("Z", "+00:00"))
        now = datetime.now(latest_time.tzinfo) if latest_time.tzinfo else datetime.utcnow()
        age = now - latest_time
        freshness = "fresh" if age <= timedelta(hours=6) else "stale"

        count = len(observations)
        return {
            "count": count,
            "latest_observed_at": latest,
            "average_temperature_c": round(sum(row["temperature_c"] for row in observations) / count, 2),
            "average_humidity_pct": round(sum(row["humidity_pct"] for row in observations) / count, 2),
            "average_pm25": round(sum(row["pm25"] for row in observations) / count, 2),
            "freshness": freshness,
        }
