import os
import tempfile
import unittest

from citypulse import CityPulse, DataValidationError


class CityPulseTests(unittest.TestCase):
    def setUp(self):
        handle, self.database = tempfile.mkstemp(suffix=".sqlite3")
        os.close(handle)
        os.unlink(self.database)
        self.pulse = CityPulse(self.database)

    def tearDown(self):
        if os.path.exists(self.database):
            os.unlink(self.database)

    def test_valid_record_is_ingested(self):
        result = self.pulse.ingest([{
            "city": "Hyderabad",
            "observed_at": "2026-12-22T12:00:00Z",
            "temperature_c": 24,
            "humidity_pct": 55,
            "pm25": 42,
            "source": "demo-feed",
        }])
        self.assertEqual(result, {"accepted": 1, "rejected": 0})

    def test_duplicate_is_not_counted_as_accepted_again(self):
        record = {
            "city": "Hyderabad", "observed_at": "2026-12-22T12:00:00Z",
            "temperature_c": 24, "humidity_pct": 55, "pm25": 42, "source": "demo-feed",
        }
        self.pulse.ingest([record])
        result = self.pulse.ingest([record])
        self.assertEqual(result, {"accepted": 0, "rejected": 0})

    def test_invalid_measurement_is_rejected(self):
        with self.assertRaises(DataValidationError):
            self.pulse.validate({
                "city": "Hyderabad", "observed_at": "2026-12-22T12:00:00Z",
                "temperature_c": 24, "humidity_pct": 140, "pm25": 42, "source": "demo-feed",
            })


if __name__ == "__main__":
    unittest.main()
