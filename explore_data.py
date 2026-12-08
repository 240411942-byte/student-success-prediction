
import csv
from sklearn.model_selection import train_test_split

with open("student-mat.csv", "r", encoding="utf-8") as file:
    reader = csv.DictReader(file, delimiter=";")
    students = list(reader)

    print("Total students:", len(students))
    print("Total columns:", len(reader.fieldnames))

    print("Column names:")
    print(reader.fieldnames)

print("\nFirst 5 students:")

for i, student in enumerate(students):
    if i >= 5:
        break

    print(student)

features = ["studytime", "absences", "failures", "G1", "G2"]

X = []
y = []

for student in students:
    student_features = [
        int(student[column])
        for column in features
    ]

    X.append(student_features)

    final_grade = int(student["G3"])

    if final_grade >= 10:
        y.append(1)
    else:
        y.append(0)

print("\nFirst student X:", X[0])
print("First student y:", y[0])
print("Total X:", len(X))
print("Total y:", len(y))

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
    stratify=y
)

print("\nTraining students:", len(X_train))
print("Testing students:", len(X_test))
print("Training labels:", len(y_train))
print("Testing labels:", len(y_test))


from sklearn.linear_model import LogisticRegression

model = LogisticRegression(max_iter=1000)

model.fit(X_train, y_train)

print("\nModel training completed!")



y_pred = model.predict(X_test)

print("\n79 predictions:", y_pred[:79])
print("79 actual results:", y_test[:79])

print("Total predictions:", len(y_pred))


from sklearn.metrics import accuracy_score

accuracy = accuracy_score(y_test, y_pred)

print("\nModel accuracy:", accuracy)
print(f"Accuracy percentage: {accuracy * 100:.2f}%")



from sklearn.metrics import confusion_matrix

cm = confusion_matrix(y_test, y_pred)

print("\nConfusion Matrix:")
print(cm)




from sklearn.metrics import precision_score
from sklearn.metrics import recall_score
from sklearn.metrics import f1_score

precision = precision_score(y_test, y_pred)
recall = recall_score(y_test, y_pred)
f1 = f1_score(y_test, y_pred)

print(f"\nPrecision: {precision * 100:.2f}%")
print(f"Recall: {recall * 100:.2f}%")
print(f"F1-Score: {f1 * 100:.2f}%")

