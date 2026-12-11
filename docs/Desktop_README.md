# Student Success Prediction System

**Developer:** Omar Badir

## Project Description

A machine learning application that predicts whether a student will pass or fail based on academic performance, study time, absences, and previous failures.

## Technologies Used

- Python
- PostgreSQL
- SQL
- Scikit-learn
- Logistic Regression
- Tkinter
- Joblib
- Psycopg
- Python-dotenv

## Dataset

- Dataset: UCI Student Performance
- Total students: 395
- Training students: 316
- Testing students: 79

## Model Performance

| Metric | Result |
|---|---:|
| Accuracy | 87.34% |
| Precision | 93.88% |
| Recall | 86.79% |
| F1-Score | 90.20% |
| Correct predictions | 69 |
| Incorrect predictions | 10 |

## Project Features

- PostgreSQL database integration
- CSV data import
- Machine learning model training
- Prediction storage
- Graphical user interface
- Pass probability estimation
- Input validation
- Environment-based database configuration

## Project Files

- `database.py` — Database connection
- `main.py` — Database connection test
- `explore_data.py` — Data exploration
- `import_data.py` — CSV data import
- `train_from_db.py` — Model training
- `student_model.pkl` — Saved model
- `app.py` — Graphical user interface
- `student-mat.csv` — Dataset
- `.env` — Database configuration
- `.gitignore` — Git exclusions
- `pyproject.toml` — Project dependencies
- `uv.lock` — Dependency lock file

## How to Run

1. Install Python, PostgreSQL, and uv.
2. Create the required database and tables.
3. Configure the database connection in a local `.env` file.
4. Run `uv sync`.
5. Run `uv run python import_data.py`.
6. Run `uv run python train_from_db.py`.
7. Run `uv run python app.py`.

## Security

Database credentials are stored in a local `.env` file and must not be uploaded to GitHub.

## Limitations

The model was evaluated on 79 test samples. Predictions are estimates, not guaranteed academic outcomes. The application requires the first and second period grades to make predictions.

## Conclusion

This project demonstrates the integration of database management, Python programming, machine learning, and graphical user interface development into a functional desktop application.

## Dataset Source and License

Cortez, P. (2008). Student Performance [Dataset].
UCI Machine Learning Repository.

Source: https://doi.org/10.24432/C5TG7T

License: CC BY 4.0
https://creativecommons.org/licenses/by/4.0/

This project uses the Mathematics dataset
(student-mat.csv) containing 395 records.
Five features are selected for model training,
and G3 is converted into a binary pass/fail target.