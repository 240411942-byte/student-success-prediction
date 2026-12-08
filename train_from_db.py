import joblib
from database import get_connection
from sklearn.model_selection import train_test_split

conn = get_connection()

cursor = conn.cursor()

cursor.execute("""
    SELECT student_id, studytime, absences, failures, g1, g2, g3
    FROM student_data
    ORDER BY student_id
""")

students = cursor.fetchall()

print("Total students:", len(students))
print("First student:", students[0])

cursor.close()
conn.close()



X = []
y = []
student_ids = []

for student in students:
    student_ids.append(student[0])

    X.append(list(student[1:6]))

    final_grade = student[6]

    if final_grade >= 10:
        y.append(1)
    else:
        y.append(0)


print("\nFirst student X:", X[0])
print("First student y:", y[0])
print("Total X:", len(X))
print("Total y:", len(y))


X_train, X_test, y_train, y_test, ids_train, ids_test = train_test_split(
    X,
    y,
    student_ids,
    test_size=0.2,
    random_state=42,
    stratify=y
)


print("\nTraining students:", len(X_train))
print("Testing students:", len(X_test))



from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score

model = LogisticRegression(max_iter=1000)

model.fit(X_train, y_train)
joblib.dump(model, "student_model.pkl")
print("Model saved successfully!")

y_pred = model.predict(X_test)

accuracy = accuracy_score(y_test, y_pred)

print("\nModel training completed!")
print(f"Model accuracy: {accuracy * 100:.2f}%")

print("Testing student IDs:", len(ids_test))
print("First 5 IDs:", ids_test[:5])


conn = get_connection()

cursor = conn.cursor()

for student_id, actual, predicted in zip(ids_test, y_test, y_pred):

    actual = int(actual)
    predicted = int(predicted)

    is_correct = actual == predicted

    cursor.execute("""
        INSERT INTO predictions
        (student_id, actual_result, predicted_result, is_correct)
        VALUES (%s, %s, %s, %s)
        ON CONFLICT (student_id)
        DO UPDATE SET
            actual_result = EXCLUDED.actual_result,
            predicted_result = EXCLUDED.predicted_result,
            is_correct = EXCLUDED.is_correct
    """, (student_id, actual, predicted, is_correct))

conn.commit()

print("\nPredictions saved successfully!")
print("Total saved predictions:", len(y_pred))

cursor.close()
conn.close()
