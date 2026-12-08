CREATE TABLE IF NOT EXISTS student_data (
    student_id SERIAL PRIMARY KEY,
    studytime INTEGER,
    absences INTEGER,
    failures INTEGER,
    g1 INTEGER,
    g2 INTEGER,
    g3 INTEGER
);

CREATE TABLE IF NOT EXISTS predictions (
    prediction_id SERIAL PRIMARY KEY,
    student_id INTEGER NOT NULL UNIQUE,
    actual_result INTEGER NOT NULL,
    predicted_result INTEGER NOT NULL,
    is_correct BOOLEAN NOT NULL,
    FOREIGN KEY (student_id)
        REFERENCES student_data(student_id)
);