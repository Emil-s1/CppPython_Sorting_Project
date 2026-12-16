
import random
import subprocess
import time
import os
import tempfile
import statistics
import csv
from pathlib import Path

# Настройки тестирования
SIZE = 100_000
TESTS = 10

COMPILER = r"C:\msys64\ucrt64\bin\g++.exe"
PROJECT_DIR = Path(__file__).resolve().parent
CPP_FILE = PROJECT_DIR / "sort.cpp"
CSV_FILE = PROJECT_DIR / "sorting_results.csv"


def extract_section(output, start_marker, end_marker):
    if start_marker not in output or end_marker not in output:
        raise ValueError("Не найдены маркеры результата C++.")

    return output.split(start_marker, 1)[1].split(end_marker, 1)[0].strip()


def main():
    print("=" * 60)
    print("          СРАВНЕНИЕ ПРОИЗВОДИТЕЛЬНОСТИ C++ И PYTHON")
    print("=" * 60)

    if not CPP_FILE.exists():
        print(f"\nОшибка: файл {CPP_FILE.name} не найден!")
        return

    # Подготовка данных
    print(f"\nГенерация {SIZE:,} случайных чисел...")

    random.seed(42)
    numbers = [random.randint(0, 1_000_000) for _ in range(SIZE)]

    print("Данные готовы!")

    env = os.environ.copy()
    env["PATH"] = (
        r"C:\msys64\ucrt64\bin;" + env.get("PATH", "")
    )

    with tempfile.TemporaryDirectory() as temp_dir:
        executable = os.path.join(temp_dir, "sort.exe")

        # Компиляция C++
        print("\nКомпиляция C++...")

        try:
            subprocess.run(
                [
                    COMPILER,
                    str(CPP_FILE),
                    "-O2",
                    "-std=c++17",
                    "-o",
                    executable
                ],
                check=True,
                capture_output=True,
                text=True,
                env=env
            )
        except subprocess.CalledProcessError as error:
            print("\nОшибка компиляции:")
            print(error.stderr)
            return

        print("Компиляция завершена!")

        # Передача данных C++
        cpp_input = (
            f"{SIZE} {TESTS}\n"
            + " ".join(map(str, numbers))
        )

        print("\nВыполнение тестов C++...")

        try:
            cpp_result = subprocess.run(
                [executable],
                input=cpp_input,
                capture_output=True,
                text=True,
                encoding="utf-8",
                check=True,
                env=env
            )
        except subprocess.CalledProcessError as error:
            print("\nОшибка выполнения C++:")
            print(error.stderr)
            return

        output = cpp_result.stdout

        # Получение времени C++
        cpp_times_ns = [
            int(value)
            for value in extract_section(
                output, "TIMES_BEGIN", "TIMES_END"
            ).split()
        ]

        if len(cpp_times_ns) != TESTS:
            print("Ошибка: C++ вернул неправильное количество тестов.")
            return

        cpp_times = [
            value / 1_000_000_000
            for value in cpp_times_ns
        ]

        # Получение отсортированного массива C++
        cpp_sorted = list(map(
            int,
            extract_section(
                output, "DATA_BEGIN", "DATA_END"
            ).split()
        ))

        print("Тесты C++ завершены!")

        # Тестирование Python
        print("\nВыполнение тестов Python...")

        python_times = []
        python_sorted = None

        for test in range(TESTS):
            # Копирование до начала измерения
            python_data = numbers.copy()

            start = time.perf_counter_ns()
            python_data.sort()
            end = time.perf_counter_ns()

            python_times.append(
                (end - start) / 1_000_000_000
            )

            python_sorted = python_data

            print(f"Тест {test + 1}/{TESTS} завершён")

        # Полная проверка результатов
        print("\nПроверка результатов...")

        if cpp_sorted != python_sorted:
            print("ОШИБКА: результаты сортировки различаются!")
            return

        print("Результаты C++ и Python полностью совпадают!")

        # Расчёты
        cpp_average = statistics.mean(cpp_times)
        python_average = statistics.mean(python_times)

        cpp_median = statistics.median(cpp_times)
        python_median = statistics.median(python_times)

        ratio = max(cpp_average, python_average) / min(
            cpp_average, python_average
        )

        difference_percent = (
            abs(cpp_average - python_average)
            / max(cpp_average, python_average)
        ) * 100

        # Сохранение CSV
        with open(
            CSV_FILE,
            "w",
            newline="",
            encoding="utf-8-sig"
        ) as file:
            writer = csv.writer(file, delimiter=";")

            writer.writerow([
                "Номер теста",
                "C++ (сек.)",
                "Python (сек.)"
            ])

            for i in range(TESTS):
                writer.writerow([
                    i + 1,
                    f"{cpp_times[i]:.9f}",
                    f"{python_times[i]:.9f}"
                ])

            writer.writerow([])
            writer.writerow(["Показатель", "C++", "Python"])

            writer.writerow([
                "Среднее время",
                f"{cpp_average:.9f}",
                f"{python_average:.9f}"
            ])

            writer.writerow([
                "Медианное время",
                f"{cpp_median:.9f}",
                f"{python_median:.9f}"
            ])

            writer.writerow([
                "Количество элементов",
                SIZE,
                SIZE
            ])

            writer.writerow([
                "Количество тестов",
                TESTS,
                TESTS
            ])

        # Вывод результатов
        print("\n" + "=" * 60)
        print("                    РЕЗУЛЬТАТЫ")
        print("=" * 60)

        print(f"\nКоличество элементов: {SIZE:,}")
        print(f"Количество тестов: {TESTS}")

        print("\nРЕЗУЛЬТАТЫ КАЖДОГО ТЕСТА")
        print("-" * 48)
        print(f"{'Тест':<10}{'C++ (сек.)':<19}{'Python (сек.)'}")
        print("-" * 48)

        for i in range(TESTS):
            print(
                f"{i + 1:<10}"
                f"{cpp_times[i]:<19.8f}"
                f"{python_times[i]:.8f}"
            )

        print("\nСРЕДНИЕ И МЕДИАННЫЕ ПОКАЗАТЕЛИ")
        print("-" * 48)
        print(f"C++ среднее:       {cpp_average:.8f} сек.")
        print(f"Python среднее:    {python_average:.8f} сек.")
        print(f"C++ медиана:       {cpp_median:.8f} сек.")
        print(f"Python медиана:    {python_median:.8f} сек.")

        print("\nСРАВНЕНИЕ")
        print("-" * 48)

        if cpp_average < python_average:
            print(f"C++ быстрее в {ratio:.2f} раза.")
            print(
                f"Экономия времени относительно Python: "
                f"{difference_percent:.2f}%"
            )
        elif python_average < cpp_average:
            print(f"Python быстрее в {ratio:.2f} раза.")
            print(
                f"Экономия времени относительно C++: "
                f"{difference_percent:.2f}%"
            )
        else:
            print("Среднее время сортировки одинаковое.")

        print("\nПроверка массивов: УСПЕШНО")
        print(f"Отчёт сохранён: {CSV_FILE.name}")

        print("\n" + "=" * 60)
        print("                  ТЕСТ ЗАВЕРШЁН")
        print("=" * 60)


if __name__ == "__main__":
    main()
