
import csv
import matplotlib.pyplot as plt
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent
CSV_FILE = PROJECT_DIR / "sorting_results.csv"
IMAGE_FILE = PROJECT_DIR / "sorting_comparison.png"

cpp_times = []
python_times = []

with open(CSV_FILE, "r", encoding="utf-8-sig") as file:
    reader = csv.reader(file, delimiter=";")
    next(reader)

    for row in reader:
        if len(row) < 3:
            continue

        try:
            test_number = int(row[0])
            cpp_times.append(float(row[1]))
            python_times.append(float(row[2]))
        except ValueError:
            continue

if not cpp_times or not python_times:
    raise ValueError("В CSV-файле не найдены результаты тестов.")

cpp_average = sum(cpp_times) / len(cpp_times)
python_average = sum(python_times) / len(python_times)

labels = ["C++", "Python"]
values = [cpp_average, python_average]

plt.figure(figsize=(10, 6))

bars = plt.bar(
    labels,
    values,
    width=0.5
)

plt.title("C++ vs Python — Sorting Performance", fontsize=15)
plt.ylabel("Average sorting time (seconds)")
plt.grid(axis="y", linestyle="--", alpha=0.4)

for bar, value in zip(bars, values):
    plt.text(
        bar.get_x() + bar.get_width() / 2,
        bar.get_height(),
        f"{value:.5f} sec",
        ha="center",
        va="bottom",
        fontsize=11
    )

plt.tight_layout()
plt.savefig(IMAGE_FILE, dpi=200)
plt.show()

print(f"График сохранён: {IMAGE_FILE.name}")
