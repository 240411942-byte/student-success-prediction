import tkinter as tk
import joblib
from pathlib import Path

model = joblib.load(
    Path(__file__).parent / "student_model.pkl"
)

window = tk.Tk()
window.title("Student Success Prediction")
window.geometry("500x700")
window.configure(bg="#f0f4f8")

title = tk.Label(
    window,
    text="Student Success Prediction",
    font=("Arial", 20, "bold"),
    bg="#f0f4f8"
)

title.pack(pady=25)

fields = [
    "Study Time (1-4)",
    "Absences",
    "Previous Failures (0-3)",
    "G1 Grade (0-20)",
    "G2 Grade (0-20)"
]

entries = []

for field in fields:
    label = tk.Label(
        window,
        text=field,
        font=("Arial", 12),
        bg="#f0f4f8"
    )
    label.pack(pady=3)

    entry = tk.Entry(
        window,
        font=("Arial", 12),
        justify="center"
    )
    entry.pack(pady=5)

    entries.append(entry)


def predict_result():
    try:
        values = [int(entry.get()) for entry in entries]

        studytime, absences, failures, g1, g2 = values

        if not (
            1 <= studytime <= 4
            and absences >= 0
            and 0 <= failures <= 3
            and 0 <= g1 <= 20
            and 0 <= g2 <= 20
        ):
            raise ValueError

        prediction = model.predict([values])[0]

        probability = model.predict_proba([values])[0][1]

        if prediction == 1:
            result.config(
                text=f"PASSED\nPass probability: {probability:.1%}",
                fg="green"
            )
        else:
            result.config(
                text=f"FAILED\nPass probability: {probability:.1%}",
                fg="red"
            )

    except ValueError:
        result.config(
            text="Please enter valid numbers!",
            fg="red"
        )


button = tk.Button(
    window,
    text="Predict Result",
    font=("Arial", 14, "bold"),
    bg="#2563eb",
    fg="white",
    width=20,
    command=predict_result
)

button.pack(pady=20)

result = tk.Label(
    window,
    text="",
    font=("Arial", 16, "bold"),
    bg="#f0f4f8"
)

result.pack(pady=10)

window.mainloop()