"""Exercise Flask with the original CSV and a disposable SQL test adapter."""
import re
import sqlite3
import unittest
from datetime import datetime, timezone
from unittest.mock import patch

import psycopg

from app import app
from project import dataset


sqlite3.register_converter("timestamp", lambda value: datetime.fromtimestamp(int(value), timezone.utc))


class RouteTests(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(":memory:", detect_types=sqlite3.PARSE_COLNAMES)
        self.addCleanup(self.db.close)
        self.db.row_factory = sqlite3.Row
        self.db.executescript("""
            CREATE TABLE student_data (
                student_id INTEGER PRIMARY KEY, studytime INTEGER, absences INTEGER,
                failures INTEGER, g1 INTEGER, g2 INTEGER, g3 INTEGER
            );
            CREATE TABLE web_predictions (
                id INTEGER PRIMARY KEY, studytime INTEGER, absences INTEGER,
                failures INTEGER, g1 INTEGER, g2 INTEGER, predicted_result INTEGER,
                pass_probability REAL, created_at INTEGER DEFAULT 0
            );
        """)
        self.db.executemany(
            "INSERT INTO student_data VALUES (?, ?, ?, ?, ?, ?, ?)",
            ((i, *row) for i, row in enumerate(dataset(), 1)),
        )
        self.client = app.test_client()
        self.patch = patch("app.connect", return_value=self)
        self.patch.start()
        self.addCleanup(self.patch.stop)

    def __enter__(self):
        self.db.__enter__()
        return self

    def __exit__(self, *args):
        return self.db.__exit__(*args)

    def execute(self, sql, values=()):
        return self.db.execute(sql.replace("%s", "?").replace("SELECT * FROM web_predictions", """
            SELECT id, studytime, absences, failures, g1, g2, predicted_result,
                   pass_probability, created_at AS "created_at [timestamp]"
            FROM web_predictions
        """), values)

    def form(self):
        page = self.client.get("/predict").get_data(as_text=True)
        token = re.search(r'name="csrf" value="([^"]+)"', page)[1]
        values = dict(zip(("studytime", "absences", "failures", "g1", "g2"), dataset()[0][:5]))
        return dict(values, csrf=token)

    def test_pages_search_filters_and_pagination(self):
        dashboard = self.client.get("/")
        for number in (395, 265, 10.42):
            self.assertIn(f"<strong>{number}</strong>", dashboard.get_data(as_text=True))
        for path in ("/", "/students", "/performance", "/predict", "/history"):
            self.assertEqual(self.client.get(path).status_code, 200)
        self.assertIn("<td>1</td>", self.client.get("/students?id=1&status=fail").get_data(as_text=True))
        for query in ("id=1&status=pass", "id=9999999999", "id=1%27"):
            self.assertIn("No records", self.client.get("/students?" + query).get_data(as_text=True))
        self.assertIn("<td>26</td>", self.client.get("/students?page=2").get_data(as_text=True))

    def test_server_rejects_out_of_range_or_malformed_fields(self):
        valid = self.form()
        for key, value in (("g1", 25), ("g2", -1), ("g1", "10.5"), ("g1", "abc"),
                           ("studytime", 5), ("absences", -1), ("failures", 4)):
            with self.subTest(key=key, value=value):
                self.assertEqual(self.client.post("/predict", data=dict(valid, **{key: value})).status_code, 422)
        valid.pop("g2")
        self.assertEqual(self.client.post("/predict", data=valid).status_code, 422)
        self.assertEqual(self.client.post("/predict", data=dict(valid, csrf="wrong")).status_code, 400)
        self.assertEqual(self.client.post("/predict", data=dict(valid, g1="1" * 17000)).status_code, 413)
        self.assertEqual(self.db.execute("SELECT count(*) FROM web_predictions").fetchone()[0], 0)

    def test_real_model_records_prediction_and_shows_history(self):
        response = self.client.post("/predict", data=self.form())
        self.assertEqual(response.status_code, 303)
        entry_id = int(response.location.rsplit("/", 1)[-1])
        entry = self.db.execute("SELECT * FROM web_predictions WHERE id = ?", (entry_id,)).fetchone()
        self.assertEqual(entry["predicted_result"], 0)
        self.assertAlmostEqual(entry["pass_probability"], 0.00126934268514755)
        for path in (response.location, "/history"):
            self.assertIn(f"/history/{entry_id}", self.client.get(path).get_data(as_text=True))
        self.assertEqual(self.client.get("/history/999999").status_code, 404)

    def test_security_headers_and_database_error(self):
        with patch("app.connect", side_effect=psycopg.OperationalError("sensitive detail")):
            with self.assertLogs("app", level="ERROR") as captured:
                response = self.client.get("/")
            self.assertEqual(response.status_code, 503)
            self.assertNotIn("sensitive detail", response.get_data(as_text=True))
            self.assertNotIn("sensitive detail", " ".join(captured.output))
        self.assertIn("frame-ancestors 'none'", response.headers["Content-Security-Policy"])
        self.assertEqual(response.headers["Cache-Control"], "no-store")
        self.assertEqual(self.client.get("/", base_url="http://outside.example").status_code, 400)
