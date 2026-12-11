import csv
import os
from functools import lru_cache
from pathlib import Path

import joblib
import psycopg
from dotenv import load_dotenv
from psycopg.rows import dict_row
from sklearn.metrics import confusion_matrix, precision_recall_fscore_support
from sklearn.model_selection import train_test_split

ROOT = Path(__file__).resolve().parent
ORIGINAL = ROOT.parent
load_dotenv(ROOT / ".env")
FEATURES = {
    "studytime": (1, 4),
    "absences": (0, 2147483647),
    "failures": (0, 3),
    "g1": (0, 20),
    "g2": (0, 20),
}


def connect():
    return psycopg.connect(
        os.getenv("DATABASE_URL", ""),
        host=os.getenv("DB_HOST"), port=os.getenv("DB_PORT"),
        dbname=os.getenv("DB_NAME"), user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"), row_factory=dict_row, connect_timeout=5,
        options="-c timezone=UTC",
    )


def dataset():
    with (ORIGINAL / "student-mat.csv").open(encoding="utf-8-sig", newline="") as source:
        reader = csv.DictReader(source, delimiter=";")
        return [tuple(int(row[key]) for key in ("studytime", "absences", "failures",
                                                "G1", "G2", "G3")) for row in reader]


def initialize(db):
    db.execute("SELECT pg_advisory_xact_lock(74639102)")
    db.execute((ORIGINAL / "schema.sql").read_text(encoding="utf-8"))
    db.execute((ROOT / "web_schema.sql").read_text(encoding="utf-8"))
    db.execute("LOCK TABLE student_data IN SHARE ROW EXCLUSIVE MODE")
    count = db.execute("SELECT count(*) AS n FROM student_data").fetchone()["n"]
    if count == 0:
        rows = dataset()
        with db.cursor() as cursor:
            cursor.executemany("""
                INSERT INTO student_data (studytime, absences, failures, g1, g2, g3)
                VALUES (%s, %s, %s, %s, %s, %s)
            """, rows)
        count = len(rows)
    return count


def validate(form):
    values = [int(form[field]) for field in FEATURES]
    if any(not low <= value <= high for value, (low, high) in zip(values, FEATURES.values())):
        raise ValueError("outside model input bounds")
    return values


@lru_cache(maxsize=1)
def load_model():
    return joblib.load(ORIGINAL / "student_model.pkl")


@lru_cache(maxsize=1)
def metrics():
    rows = dataset()
    features = [row[:5] for row in rows]
    targets = [int(row[5] >= 10) for row in rows]
    train, test, _, actual = train_test_split(
        features, targets, test_size=0.2, random_state=42, stratify=targets,
    )
    predicted = load_model().predict(test)
    tn, fp, fn, tp = confusion_matrix(actual, predicted, labels=[0, 1]).ravel()
    precision, recall, f1, _ = precision_recall_fscore_support(
        actual, predicted, average="binary", zero_division=0,
    )
    return dict(train=len(train), test=len(test), tn=int(tn), fp=int(fp), fn=int(fn),
                tp=int(tp), accuracy=float((tn + tp) / len(test)), precision=float(precision),
                recall=float(recall), f1=float(f1))
