
import csv
from database import get_connection

conn = get_connection()

cursor = conn.cursor()

print("Database connected successfully!")


cursor.execute("SELECT COUNT(*) FROM student_data")
count = cursor.fetchone()[0]

if count == 0:
    with open("student-mat.csv", "r", encoding="utf-8") as file:
        reader = csv.DictReader(file, delimiter=";")

        for student in reader:
            cursor.execute("""
                INSERT INTO student_data
                (studytime, absences, failures, g1, g2, g3)
                VALUES (%s, %s, %s, %s, %s, %s)
            """, (
                int(student["studytime"]),
                int(student["absences"]),
                int(student["failures"]),
                int(student["G1"]),
                int(student["G2"]),
                int(student["G3"])
            ))

    conn.commit()
    print("Data imported successfully!")

else:
    print("Data already exists!")

cursor.close()
conn.close()

