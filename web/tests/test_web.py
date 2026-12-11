import os
import re
import unittest

from app import app
from project import connect, dataset, metrics


class ModelTests(unittest.TestCase):
    def test_original_dataset_and_holdout(self):
        self.assertEqual(len(dataset()), 395)
        results = metrics()
        self.assertEqual((results["train"], results["test"]), (316, 79))
        self.assertEqual([results[key] for key in ("tn", "fp", "fn", "tp")], [23, 3, 7, 46])
        self.assertAlmostEqual(results["accuracy"], 69 / 79)

    def test_languages_and_validation(self):
        client = app.test_client()
        for code, direction in (("ar", "rtl"), ("tr", "ltr"), ("en", "ltr")):
            page = client.get(f"/performance?lang={code}")
            self.assertEqual(page.status_code, 200)
            self.assertIn(f'lang="{code}" dir="{direction}"', page.get_data(as_text=True))
            self.assertIn("87.34%", page.get_data(as_text=True))
        with client.get("/static/theme.js") as script:
            self.assertEqual(script.status_code, 200)
        self.assertEqual(client.post("/predict", data={}).status_code, 400)
        form = client.get("/predict").get_data(as_text=True)
        token = re.search(r'name="csrf" value="([^"]+)"', form)[1]
        self.assertEqual(client.post("/predict", data={"csrf": token, "studytime": 5}).status_code, 422)


@unittest.skipUnless(os.getenv("RUN_DATABASE_TESTS") == "1", "requires a disposable PostgreSQL database")
class DatabaseTests(unittest.TestCase):
    def test_import_dashboard_filters_and_prediction_history(self):
        runner = app.test_cli_runner()
        for _ in range(2):
            outcome = runner.invoke(args=["init-db"])
            self.assertEqual(outcome.exit_code, 0, repr(outcome.exception))
            self.assertIn("395", outcome.output)
        client = app.test_client()
        overview = client.get("/")
        self.assertEqual(overview.status_code, 200)
        for value in ("395", "265", "10.42"):
            self.assertIn(f"<strong>{value}</strong>", overview.get_data(as_text=True))
        student = client.get("/students?id=1&status=fail")
        self.assertIn("<td>1</td>", student.get_data(as_text=True))
        self.assertIn("No records", client.get("/students?id=1&status=pass").get_data(as_text=True))
        self.assertEqual(client.get("/students?id=9999999999").status_code, 200)
        self.assertEqual(client.get("/students?page=2").status_code, 200)
        form = client.get("/predict").get_data(as_text=True)
        token = re.search(r'name="csrf" value="([^"]+)"', form)[1]
        studytime, absences, failures, g1, g2, _ = dataset()[0]
        response = client.post("/predict", data=dict(csrf=token, studytime=studytime,
                               absences=absences, failures=failures, g1=g1, g2=g2))
        self.assertEqual(response.status_code, 303)
        entry_id = int(response.location.rsplit("/", 1)[-1])
        self.assertEqual(client.get(response.location + "?lang=tr").status_code, 200)
        self.assertIn(f"/history/{entry_id}", client.get("/history").get_data(as_text=True))
        with connect() as db:
            rows = db.execute("SELECT * FROM web_predictions WHERE id=%s", (entry_id,)).fetchall()
            self.assertEqual(len(rows), 1)
            self.assertEqual(rows[0]["g1"], g1)
            self.assertEqual(rows[0]["g2"], g2)
            self.assertTrue(0 <= rows[0]["pass_probability"] <= 1)
            self.assertEqual(db.execute("SELECT count(*) FROM student_data").fetchone()["count"], 395)
