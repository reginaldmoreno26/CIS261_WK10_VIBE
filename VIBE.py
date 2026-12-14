#Reginald Moreno
#CIS261
#WK10 VIBE Coding

import os
import sys
from dataclasses import dataclass, field


DATA_FILE = "student_grades.txt"


@dataclass
class Student:
    name: str
    id: str
    test1: float
    test2: float
    test3: float
    average: float = field(init=False)
    grade: str = field(init=False)

    def __post_init__(self):
        scores = (self.test1, self.test2, self.test3)
        if not all(0 <= score <= 100 for score in scores):
            raise ValueError("Test scores must be between 0 and 100.")
        self.average = (self.test1 + self.test2 + self.test3) / 3
        if self.average >= 90:
            self.grade = "A"
        elif self.average >= 80:
            self.grade = "B"
        elif self.average >= 70:
            self.grade = "C"
        elif self.average >= 60:
            self.grade = "D"
        else:
            self.grade = "F"


def get_menu_choice():
    """Read one menu key so Escape can exit immediately in a terminal."""
    if not sys.stdin.isatty():
        return input("Choice: ").strip()

    print("Choice: ", end="", flush=True)
    if os.name == "nt":
        import msvcrt

        choice = msvcrt.getwch()
        if choice in ("\x00", "\xe0"):
            msvcrt.getwch()
    else:
        import termios
        import tty

        file_descriptor = sys.stdin.fileno()
        previous_settings = termios.tcgetattr(file_descriptor)
        try:
            tty.setcbreak(file_descriptor)
            choice = sys.stdin.read(1)
        finally:
            termios.tcsetattr(
                file_descriptor, termios.TCSADRAIN, previous_settings
            )

    print("ESC" if choice == "\x1b" else choice)
    if choice in ("\x04", ""):
        raise EOFError
    return choice.strip()


def get_required_text(prompt):
    while True:
        value = input(prompt).strip()
        if not value:
            print("This field cannot be blank.")
        elif "|" in value:
            print("The pipe character (|) cannot be used in this field.")
        else:
            return value


def get_test_score(test_number):
    while True:
        try:
            score = float(input(f"Test {test_number} score (0-100): "))
        except ValueError:
            print("Enter a valid number.")
            continue

        if 0 <= score <= 100:
            return score
        print("Scores must be between 0 and 100.")


def add_student(students):
    print("\nEnter student information:")
    student = Student(
        name=get_required_text("Name: "),
        id=get_required_text("Student ID: "),
        test1=get_test_score(1),
        test2=get_test_score(2),
        test3=get_test_score(3),
    )
    students.append(student)
    print(
        f"Added {student.name}. Average: {student.average:.2f}, "
        f"Grade: {student.grade}"
    )


def display_students(students):
    if not students:
        print("\nNo student records to display.")
        return

    name_width = max(len("Name"), *(len(student.name) for student in students))
    id_width = max(len("Student ID"), *(len(student.id) for student in students))
    header = (
        f"{'Name':<{name_width}}  {'Student ID':<{id_width}}  "
        f"{'Test 1':>7}  {'Test 2':>7}  {'Test 3':>7}  "
        f"{'Average':>7}  Grade"
    )
    print()
    print(header)
    print("-" * len(header))
    for student in students:
        print(
            f"{student.name:<{name_width}}  {student.id:<{id_width}}  "
            f"{student.test1:7.2f}  {student.test2:7.2f}  "
            f"{student.test3:7.2f}  {student.average:7.2f}  "
            f"{student.grade}"
        )


def display_class_statistics(students):
    if not students:
        print("\nNo student records are available for statistics.")
        return

    averages = [student.average for student in students]
    print("\nClass Statistics")
    print(f"Highest average: {max(averages):.2f}")
    print(f"Lowest average:  {min(averages):.2f}")
    print(f"Class average:   {sum(averages) / len(averages):.2f}")


def search_student(students):
    if not students:
        print("\nNo student records are available to search.")
        return

    search_name = input("\nEnter the student's name to search: ").strip()
    matches = [
        student
        for student in students
        if search_name.casefold() in student.name.casefold()
    ]
    if matches:
        display_students(matches)
    else:
        print(f"No student found matching '{search_name}'.")


def save_students(students):
    try:
        with open(DATA_FILE, "w", encoding="utf-8") as file:
            for student in students:
                file.write(
                    f"{student.name}|{student.id}|{student.test1:.2f}|"
                    f"{student.test2:.2f}|{student.test3:.2f}|"
                    f"{student.average:.2f}|{student.grade}\n"
                )
    except OSError as error:
        print(f"Unable to save student records to {DATA_FILE}: {error}")
        return False

    print(f"Student records saved to {DATA_FILE}.")
    return True


def load_students():
    students = []
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as file:
            for line_number, line in enumerate(file, start=1):
                fields = line.rstrip("\n").split("|")
                if len(fields) != 7:
                    print(f"Skipping malformed record on line {line_number}.")
                    continue
                try:
                    student = Student(
                        name=fields[0],
                        id=fields[1],
                        test1=float(fields[2]),
                        test2=float(fields[3]),
                        test3=float(fields[4]),
                    )
                    float(fields[5])
                    if not fields[0] or not fields[1] or fields[6] not in {
                        "A",
                        "B",
                        "C",
                        "D",
                        "F",
                    }:
                        raise ValueError("invalid student data")
                except ValueError:
                    print(f"Skipping invalid record on line {line_number}.")
                    continue
                students.append(student)
    except FileNotFoundError:
        print(f"No saved records found. They will be created in {DATA_FILE}.")
    except (OSError, UnicodeError) as error:
        print(f"Unable to load student records from {DATA_FILE}: {error}")
        return []

    if students:
        print(f"Loaded {len(students)} student record(s) from {DATA_FILE}.")
    return students


def display_menu():
    print("\nStudent Grade Calculator")
    print("1. Add a student")
    print("2. Display all students")
    print("3. Display class statistics")
    print("4. Search students by name")
    print("5. Save student records")
    print("Press ESC to save and exit.")


def main():
    students = load_students()
    try:
        while True:
            display_menu()
            choice = get_menu_choice()
            if choice == "\x1b":
                save_students(students)
                print("Goodbye!")
                break
            if choice == "1":
                add_student(students)
                save_students(students)
            elif choice == "2":
                display_students(students)
            elif choice == "3":
                display_class_statistics(students)
            elif choice == "4":
                search_student(students)
            elif choice == "5":
                save_students(students)
            else:
                print("Invalid choice. Select 1-5 or press ESC to exit.")
    except (EOFError, KeyboardInterrupt):
        print("\nInput closed. Saving student records before exiting.")
        save_students(students)


if __name__ == "__main__":
    main()
