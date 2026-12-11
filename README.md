# Student Success Prediction

Omar Badir · Software Engineering, Biruni University

The Flask app displays student results, supports search and filtering, estimates pass probability, and stores predictions in PostgreSQL. The interface supports Turkish, English, and Arabic.

## Run the Flask app on Windows

Install Python 3.14 and PostgreSQL. In pgAdmin, create an empty database named `student_success_web`. Open the repository in PyCharm and run these commands in its PowerShell terminal:

```powershell
Set-Location web
py -3.14 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item -LiteralPath .env.example -Destination .env
```

If `py` does not list Python 3.14, use the full path to your Python 3.14 executable for the virtual environment command. In PyCharm, select `web\.venv\Scripts\python.exe` as the project interpreter.

Open `web/.env` locally and set the PostgreSQL credentials for the new database. If you already have a local `.env`, keep it and verify its database settings before continuing. Clear any inherited `DATABASE_URL` or `DB_*` settings that point to another database. Keep `.env` private.

```powershell
.\.venv\Scripts\python.exe -m flask --app app init-db
.\.venv\Scripts\python.exe -m flask --app app run --host 127.0.0.1
```

Open [the local dashboard](http://127.0.0.1:5000/). Initialization imports 395 records into the empty student table. Run the commands from `web/`.

## Run the tests

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
node --test tests/theme.test.cjs
```

The theme tests require Node.js. To enable the PostgreSQL integration test, create a separate empty database named `student_success_verify` in pgAdmin. Run the following in a fresh PowerShell terminal inside `web/`, with the same local PostgreSQL credentials and no inherited `DATABASE_URL`. The test seeds the verification database and writes one prediction. Use a fresh verification database for each run.

```powershell
$env:DB_NAME = 'student_success_verify'
$env:RUN_DATABASE_TESTS = '1'
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
Remove-Item Env:DB_NAME, Env:RUN_DATABASE_TESTS
```

## Project files

- `web/` contains the Flask app, templates, static assets, database schema additions, and tests.
- The repository root contains the original Tkinter app, training scripts, dataset, and saved model. See the [desktop app instructions](docs/Desktop_README.md).
- [Architecture](docs/Mimari.md), [project report](docs/Proje_Raporu.md), and [defense notes](docs/Savunma_TR_AR.md) are available in Turkish, with Arabic in the defense notes.

## Dataset and model

The project uses the 395 Mathematics records from P. Cortez, *Student Performance* (2008), UCI Machine Learning Repository. The dataset is licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). [Dataset DOI](https://doi.org/10.24432/C5TG7T).

The logistic regression model achieved 87.34% accuracy (69 of 79 correct), 93.88% precision, 86.79% recall, and a 90.20% F1 score on the held-out samples. These results describe the held-out split. The model uses study time, absences, previous failures, and the first two period grades.
