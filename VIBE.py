#Reginald Moreno
#CIS261
#WK10 VIBE Coding

#https://github.com/reginaldmoreno26/CIS261_WK10_VIBE/blob/main/VIBE.py

from dataclasses import dataclass, field

DATA_FILE = "student_grades.txt"
VALID_GRADES = {"A", "B", "C", "D", "F"}


@dataclass
class Student:
    """Stores a student's scores and automatically computes average and grade."""

    name: str
    id: str
    test1: float
    test2: float
    test3: float
    # Computed fields are excluded from __init__ and set in __post_init__
    average: float = field(init=False)
    grade: str = field(init=False)

    def __post_init__(self) -> None:
        scores = (self.test1, self.test2, self.test3)
        if not all(0 <= score <= 100 for score in scores):
            raise ValueError("All test scores must be between 0 and 100.")
        self.average = sum(scores) / len(scores)
        self.grade = calculate_letter_grade(self.average)


def calculate_letter_grade(average: float) -> str:
    """Convert a numeric average (0-100) into a standard letter grade."""
    if average >= 90:
        return "A"
    if average >= 80:
        return "B"
    if average >= 70:
        return "C"
    if average >= 60:
        return "D"
    return "F"


def get_required_text(prompt: str) -> str:
    """Prompt until non-empty text without the pipe delimiter is entered."""
    while True:
        value = input(prompt).strip()
        if not value:
            print("Error: This field cannot be blank.")
        elif "|" in value:
            # Pipe '|' is our file delimiter, so allowing it would corrupt rows
            print("Error: The pipe character (|) cannot be used.")
        else:
            return value


def get_test_score(test_number: int) -> float:
    """Prompt until a valid numeric score between 0 and 100 is entered."""
    while True:
        try:
            score = float(input(f"Test {test_number} score (0-100): "))
        except ValueError:
            print("Error: Please enter a valid number.")
            continue

        if 0 <= score <= 100:
            return score
        print("Error: Score must be between 0 and 100.")


def add_student(students: list[Student]) -> None:
    """Collect validated student info, create a Student object, and store it."""
    print("\n--- Add a New Student ---")
    student = Student(
        name=get_required_text("Name: "),
        id=get_required_text("Student ID: "),
        test1=get_test_score(1),
        test2=get_test_score(2),
        test3=get_test_score(3),
    )
    students.append(student)
    print(
        f"Added {student.name} ({student.id}) | "
        f"Average: {student.average:.2f} | Grade: {student.grade}"
    )


def display_students(students: list[Student]) -> None:
    """Print student records in a dynamically aligned table."""
    if not students:
        print("\nNo student records to display.")
        return

    # Calculate column widths dynamically so long names/IDs never break layout
    name_width = max(len("Name"), *(len(s.name) for s in students))
    id_width = max(len("Student ID"), *(len(s.id) for s in students))

    header = (
        f"{'Name':<{name_width}}  {'Student ID':<{id_width}}  "
        f"{'Test 1':>7}  {'Test 2':>7}  {'Test 3':>7}  "
        f"{'Average':>7}  {'Grade':>5}"
    )
    print()
    print(header)
    print("-" * len(header))
    for student in students:
        print(
            f"{student.name:<{name_width}}  {student.id:<{id_width}}  "
            f"{student.test1:7.2f}  {student.test2:7.2f}  "
            f"{student.test3:7.2f}  {student.average:7.2f}  "
            f"{student.grade:>5}"
        )


def search_student(students: list[Student]) -> None:
    """Search student records by name using case-insensitive partial matching."""
    if not students:
        print("\nNo student records are available to search.")
        return

    query = input("\nEnter student name to search: ").strip()
    if not query:
        print("Search cancelled: no name entered.")
        return

    # casefold() handles case-insensitive matching more thoroughly than lower()
    matches = [s for s in students if query.casefold() in s.name.casefold()]
    if matches:
        print(f"\nFound {len(matches)} matching record(s):")
        display_students(matches)
    else:
        print(f"No student found matching '{query}'.")


def display_class_statistics(students: list[Student]) -> None:
    """Display highest, lowest, and overall average across all students."""
    if not students:
        print("\nNo student records are available for statistics.")
        return

    averages = [student.average for student in students]
    print("\n--- Class Statistics ---")
    print(f"Total Students:  {len(students)}")
    print(f"Highest Average: {max(averages):.2f}")
    print(f"Lowest Average:  {min(averages):.2f}")
    print(f"Class Average:   {sum(averages) / len(averages):.2f}")


def save_students(students: list[Student]) -> bool:
    """Write all student records to the pipe-delimited text file."""
    try:
        with open(DATA_FILE, "w", encoding="utf-8") as file:
            for student in students:
                file.write(
                    f"{student.name}|{student.id}|{student.test1:.2f}|"
                    f"{student.test2:.2f}|{student.test3:.2f}|"
                    f"{student.average:.2f}|{student.grade}\n"
                )
    except OSError as error:
        print(f"Error: Unable to save records to '{DATA_FILE}': {error}")
        return False

    print(f"Saved {len(students)} record(s) to '{DATA_FILE}'.")
    return True


def parse_student_line(line: str) -> Student:
    """Parse and validate a single pipe-delimited record from the data file."""
    fields = line.split("|")
    if len(fields) != 7:
        raise ValueError("Expected 7 pipe-delimited fields.")

    name, student_id, t1, t2, t3, stored_avg, stored_grade = fields
    if not name or not student_id:
        raise ValueError("Name and Student ID cannot be empty.")

    # Verify stored average is numeric and stored grade is a valid letter
    float(stored_avg)
    if stored_grade not in VALID_GRADES:
        raise ValueError("Invalid letter grade in file.")

    return Student(
        name=name,
        id=student_id,
        test1=float(t1),
        test2=float(t2),
        test3=float(t3),
    )


def load_students() -> list[Student]:
    """Load student records on startup, handling first runs and bad lines."""
    students: list[Student] = []
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as file:
            for line_number, raw_line in enumerate(file, start=1):
                line = raw_line.strip()
                if not line:
                    continue
                try:
                    students.append(parse_student_line(line))
                except ValueError as error:
                    print(f"Warning: Skipping line {line_number} ({error}).")
    except FileNotFoundError:
        # Expected on the very first run before any data has been saved
        print(f"No existing file found. '{DATA_FILE}' will be created on exit.")
        return []
    except (OSError, UnicodeError) as error:
        print(f"Error: Could not read '{DATA_FILE}': {error}")
        return []

    print(f"Loaded {len(students)} student record(s) from '{DATA_FILE}'.")
    return students


def display_menu() -> None:
    """Print the main menu options."""
    print("\n=== Student Grade Calculator ===")
    print("1. Add a New Student")
    print("2. Display All Students")
    print("3. Search by Name")
    print("4. View Class Statistics")
    print("5. Save and Exit (or type ESC)")


def main() -> None:
    """Main program loop handling user choices and clean exit."""
    students = load_students()

    try:
        while True:
            display_menu()
            choice = input("Enter choice (1-5 or ESC): ").strip()

            if choice == "1":
                add_student(students)
            elif choice == "2":
                display_students(students)
            elif choice == "3":
                search_student(students)
            elif choice == "4":
                display_class_statistics(students)
            elif choice == "5" or choice.upper() == "ESC" or choice == "\x1b":
                save_students(students)
                print("Exiting program. Goodbye!")
                return
            else:
                print("Invalid choice. Please enter 1-5 or type ESC to exit.")
    except (EOFError, KeyboardInterrupt):
        print("\nProgram interrupted. Saving records before exit...")
        save_students(students)


if __name__ == "__main__":
    main()
