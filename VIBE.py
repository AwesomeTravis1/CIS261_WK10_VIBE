"""A simple command-line student records and grade manager."""

import json
import os
import tempfile


STORAGE_FILE = "student_records.json"


def load_students():
    """Load student records from disk, or start with an empty roster."""
    if not os.path.exists(STORAGE_FILE):
        return {}

    with open(STORAGE_FILE, "r", encoding="utf-8") as file:
        students = json.load(file)

    if not isinstance(students, dict):
        raise ValueError("The student records file must contain a JSON object.")

    return students


def save_students(students):
    """Save records atomically so an interrupted write cannot corrupt the file."""
    directory = os.path.dirname(os.path.abspath(STORAGE_FILE))
    temporary_path = None
    try:
        with tempfile.NamedTemporaryFile(
            "w", encoding="utf-8", dir=directory, delete=False
        ) as file:
            temporary_path = file.name
            json.dump(students, file, indent=2)
            file.write("\n")
        os.replace(temporary_path, STORAGE_FILE)
    finally:
        if temporary_path and os.path.exists(temporary_path):
            os.remove(temporary_path)


def calculate_average(scores):
    return sum(scores) / len(scores) if scores else None


def calculate_grade(average):
    if average is None:
        return "N/A"
    if average >= 90:
        return "A"
    if average >= 80:
        return "B"
    if average >= 70:
        return "C"
    if average >= 60:
        return "D"
    return "F"


def format_student(student_id, student):
    average = calculate_average(student["scores"])
    average_text = f"{average:.1f}" if average is not None else "No scores"
    scores_text = ", ".join(f"{score:g}" for score in student["scores"]) or "None"
    return (
        f"ID: {student_id} | Name: {student['name']} | "
        f"Scores: {scores_text} | Average: {average_text} | "
        f"Grade: {calculate_grade(average)}"
    )


def prompt_score():
    while True:
        value = input("Enter test score (0-100): ").strip()
        try:
            score = float(value)
        except ValueError:
            print("Please enter a number.")
            continue
        if not 0 <= score <= 100:
            print("Score must be between 0 and 100.")
            continue
        return score


def add_student(students):
    student_id = input("Enter student ID: ").strip()
    if not student_id:
        print("Student ID cannot be empty.")
        return
    if student_id in students:
        print("That student ID already exists.")
        return

    name = input("Enter student name: ").strip()
    if not name:
        print("Student name cannot be empty.")
        return

    students[student_id] = {"name": name, "scores": []}
    print(f"Added {name}.")


def list_students(students):
    if not students:
        print("No student records found.")
        return
    for student_id in sorted(students):
        print(format_student(student_id, students[student_id]))


def add_score(students):
    student_id = input("Enter student ID: ").strip()
    student = students.get(student_id)
    if student is None:
        print("Student not found.")
        return
    score = prompt_score()
    student["scores"].append(score)
    print(f"Score added. {format_student(student_id, student)}")


def find_student(students):
    student_id = input("Enter student ID: ").strip()
    student = students.get(student_id)
    if student is None:
        print("Student not found.")
        return
    print(format_student(student_id, student))


def delete_student(students):
    student_id = input("Enter student ID: ").strip()
    if students.pop(student_id, None) is None:
        print("Student not found.")
        return
    print("Student record deleted.")


def main():
    try:
        students = load_students()
    except (OSError, json.JSONDecodeError, ValueError) as error:
        print(f"Unable to load student records: {error}")
        return

    actions = {
        "1": ("Add student", add_student),
        "2": ("List all students", list_students),
        "3": ("Add test score", add_score),
        "4": ("Find student", find_student),
        "5": ("Delete student", delete_student),
    }

    while True:
        print("\nStudent Records Manager")
        for choice, (label, _) in actions.items():
            print(f"{choice}. {label}")
        print("6. Save and exit")
        choice = input("Choose an option: ").strip()

        if choice == "6":
            try:
                save_students(students)
            except OSError as error:
                print(f"Unable to save student records: {error}")
                continue
            print(f"Records saved to {STORAGE_FILE}. Goodbye!")
            break
        action = actions.get(choice)
        if action is None:
            print("Please choose an option from 1 to 6.")
            continue

        action[1](students)
        try:
            save_students(students)
        except OSError as error:
            print(f"Unable to save student records: {error}")
