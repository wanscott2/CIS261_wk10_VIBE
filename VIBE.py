# Wanda Hill
# CIS261
# WK10 VIBE Coding

import csv
import os
import sys
import termios
import tty
from dataclasses import dataclass
from pathlib import Path
from typing import List

STUDENT_FILE = Path(__file__).resolve().parent / "student_grades.txt"

@dataclass
class StudentRecord:
    name: str
    student_id: str
    test_scores: List[float]

    @property
    def average(self) -> float:
        return sum(self.test_scores) / len(self.test_scores)

    @property
    def letter_grade(self) -> str:
        avg = self.average
        if avg >= 90:
            return "A"
        if avg >= 80:
            return "B"
        if avg >= 70:
            return "C"
        if avg >= 60:
            return "D"
        return "F"


def read_single_key(prompt: str) -> str:
    print(prompt, end='', flush=True)
    fd = sys.stdin.fileno()
    old_settings = termios.tcgetattr(fd)
    try:
        tty.setraw(fd)
        key = sys.stdin.read(1)
    finally:
        termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)
    print()
    return key


def get_float(prompt: str) -> float:
    while True:
        try:
            value = float(input(prompt))
            if value < 0 or value > 100:
                print("Please enter a score between 0 and 100.")
                continue
            return value
        except ValueError:
            print("Invalid input. Enter a number for the score.")


def get_student_record() -> StudentRecord:
    name = input("Enter student name: ").strip()
    student_id = input("Enter student ID: ").strip()
    test_scores = [
        get_float("Enter Test 1 score: "),
        get_float("Enter Test 2 score: "),
        get_float("Enter Test 3 score: "),
    ]
    return StudentRecord(name=name, student_id=student_id, test_scores=test_scores)


def load_records(filename: Path) -> List[StudentRecord]:
    records: List[StudentRecord] = []
    if not filename.exists():
        print(f"No saved records found at {filename}. Starting with an empty student list.")
        return records

    try:
        with filename.open(mode="r", newline="", encoding="utf-8") as csvfile:
            reader = csv.reader(csvfile, delimiter="|")
            for row in reader:
                if not row or row[0].strip().lower() == "name":
                    continue
                if len(row) != 7:
                    print(f"Skipping malformed line in {filename}: {row}")
                    continue
                try:
                    name, student_id, score1, score2, score3, _, _ = row
                    scores = [float(score1), float(score2), float(score3)]
                    records.append(StudentRecord(name=name, student_id=student_id, test_scores=scores))
                except ValueError:
                    print(f"Skipping invalid scores in {filename}: {row}")
                    continue
    except OSError as exc:
        print(f"Could not read from {filename}: {exc}")
    return records


def save_records(filename: Path, records: List[StudentRecord]) -> None:
    try:
        with filename.open(mode="w", newline="", encoding="utf-8") as csvfile:
            writer = csv.writer(csvfile, delimiter="|")
            writer.writerow(["name", "student_id", "test1", "test2", "test3", "average", "grade"])
            for record in records:
                writer.writerow([
                    record.name,
                    record.student_id,
                    f"{record.test_scores[0]:.2f}",
                    f"{record.test_scores[1]:.2f}",
                    f"{record.test_scores[2]:.2f}",
                    f"{record.average:.2f}",
                    record.letter_grade,
                ])
    except OSError as exc:
        print(f"Could not save records to {filename}: {exc}")


def display_records(records: List[StudentRecord]) -> None:
    if not records:
        print("No student records available.")
        return

    header = f"{'Name':<20} {'ID':<10} {'Test1':>6} {'Test2':>6} {'Test3':>6} {'Average':>8} {'Grade':>6}"
    separator = "-" * len(header)
    print(f"\n{header}")
    print(separator)
    for record in records:
        scores = record.test_scores
        print(
            f"{record.name:<20} {record.student_id:<10} "
            f"{scores[0]:>6.1f} {scores[1]:>6.1f} {scores[2]:>6.1f} "
            f"{record.average:>8.2f} {record.letter_grade:>6}"
        )
    print(separator)


def display_statistics(records: List[StudentRecord]) -> None:
    if not records:
        print("No student records available to calculate statistics.")
        return

    averages = [record.average for record in records]
    class_average = sum(averages) / len(averages)
    highest = max(averages)
    lowest = min(averages)

    print("\nClass Statistics")
    print("----------------")
    print(f"Highest average: {highest:.2f}")
    print(f"Lowest average:  {lowest:.2f}")
    print(f"Class average:   {class_average:.2f}")


def search_records(records: List[StudentRecord], query: str) -> List[StudentRecord]:
    query_lower = query.strip().lower()
    return [record for record in records if query_lower in record.name.lower()]


def prompt_menu() -> str:
    print("\nMenu")
    print("1. Add new student")
    print("2. Display all students")
    print("3. Search student by name")
    print("ESC. Exit")
    key = read_single_key("Choose an option: ")
    if key == "\x1b":
        return "exit"
    return key


def main() -> None:
    records = load_records(STUDENT_FILE)
    print("Student Grade Calculator")
    print("------------------------")
    print(f"Loaded {len(records)} saved student record(s).")

    while True:
        choice = prompt_menu()
        if choice == "exit":
            break
        if choice == "1":
            new_record = get_student_record()
            records.append(new_record)
            save_records(STUDENT_FILE, records)
            print(
                f"Added {new_record.name} with average {new_record.average:.2f} "
                f"and grade {new_record.letter_grade}."
            )
        elif choice == "2":
            display_records(records)
            display_statistics(records)
        elif choice == "3":
            search_term = input("Enter name to search: ").strip()
            matches = search_records(records, search_term)
            if matches:
                display_records(matches)
            else:
                print("No matching students found.")
        else:
            print("Unknown option. Press 1, 2, 3, or ESC.")

    if records:
        save_records(STUDENT_FILE, records)
    print("Exiting. Student data has been saved.")


if __name__ == "__main__":
    main()