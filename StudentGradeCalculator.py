1#!/usr/bin/env python3
"""
Student Grade Calculator

Features:
- Add student records (name, id, 3 test scores)
- Calculate average and letter grade automatically
- Display all students in a formatted table
- Class statistics: highest, lowest, class average
- Search for student by name (case-insensitive)
- Save/load records to/from student_grades.txt (pipe-delimited)
- Press ESC at main menu to exit
"""
import os
import sys

DATA_FILE = "student_grades.txt"


def get_single_key():
    """Read a single keypress from stdin (works on Unix)."""
    try:
        import tty, termios
    except ImportError:
        # Fallback for non-Unix systems
        return sys.stdin.read(1)

    fd = sys.stdin.fileno()
    old = termios.tcgetattr(fd)
    try:
        tty.setraw(fd)
        ch = sys.stdin.read(1)
    finally:
        termios.tcsetattr(fd, termios.TCSADRAIN, old)
    return ch


def calculate_average(t1, t2, t3):
    return (t1 + t2 + t3) / 3.0


def calculate_grade(avg):
    if avg >= 90:
        return 'A'
    if avg >= 80:
        return 'B'
    if avg >= 70:
        return 'C'
    if avg >= 60:
        return 'D'
    return 'F'


def load_records(filename):
    students = []
    if not os.path.exists(filename):
        return students
    try:
        with open(filename, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                parts = line.split('|')
                if len(parts) != 7:
                    continue
                name, sid, t1, t2, t3, avg, grd = parts
                try:
                    student = {
                        'name': name,
                        'id': sid,
                        'test1': float(t1),
                        'test2': float(t2),
                        'test3': float(t3),
                        'average': float(avg),
                        'grade': grd,
                    }
                except ValueError:
                    continue
                students.append(student)
    except Exception as e:
        print(f"Error loading records: {e}")
    return students


def save_records(filename, students):
    try:
        with open(filename, 'w', encoding='utf-8') as f:
            for s in students:
                line = f"{s['name']}|{s['id']}|{s['test1']:.2f}|{s['test2']:.2f}|{s['test3']:.2f}|{s['average']:.2f}|{s['grade']}\n"
                f.write(line)
        print(f"Saved {len(students)} record(s) to {filename}.")
    except Exception as e:
        print(f"Error saving records: {e}")


def add_student(students):
    print("Enter student information. Leave name blank to stop adding.")
    while True:
        name = input("Name: ").strip()
        if not name:
            break
        if name.upper() == 'ESC':
            print("Exit requested.")
            sys.exit(0)
        sid = input("Student ID: ").strip()
        if sid.upper() == 'ESC':
            print("Exit requested.")
            sys.exit(0)

        def get_score(prompt):
            while True:
                val = input(prompt).strip()
                if val.upper() == 'ESC':
                    print("Exit requested.")
                    sys.exit(0)
                try:
                    return float(val)
                except ValueError:
                    print("Invalid number. Please enter a numeric score.")

        t1 = get_score("Test 1 score: ")
        t2 = get_score("Test 2 score: ")
        t3 = get_score("Test 3 score: ")
        avg = calculate_average(t1, t2, t3)
        grd = calculate_grade(avg)
        student = {
            'name': name,
            'id': sid,
            'test1': t1,
            'test2': t2,
            'test3': t3,
            'average': avg,
            'grade': grd,
        }
        students.append(student)
        print(f"Added {name} (Average: {avg:.2f}, Grade: {grd})")


def display_students(students):
    if not students:
        print("No student records available.")
        return
    widths = [20, 10, 8, 8, 8, 9, 6]
    headers = ["Name", "ID", "Test1", "Test2", "Test3", "Average", "Grade"]
    row_fmt = "".join(f"{{:<{w}}} " for w in widths)
    print(row_fmt.format(*headers))
    print('-' * (sum(widths) + len(widths) * 1))
    for s in students:
        print(row_fmt.format(
            s['name'][:widths[0]-1],
            s['id'][:widths[1]-1],
            f"{s['test1']:.2f}",
            f"{s['test2']:.2f}",
            f"{s['test3']:.2f}",
            f"{s['average']:.2f}",
            s['grade']
        ))


def class_statistics(students):
    if not students:
        print("No students to compute statistics.")
        return
    avgs = [s['average'] for s in students]
    highest = max(avgs)
    lowest = min(avgs)
    class_avg = sum(avgs) / len(avgs)
    h_names = [s['name'] for s in students if abs(s['average'] - highest) < 1e-9]
    l_names = [s['name'] for s in students if abs(s['average'] - lowest) < 1e-9]
    print(f"Highest average: {highest:.2f} - {', '.join(h_names)}")
    print(f"Lowest average: {lowest:.2f} - {', '.join(l_names)}")
    print(f"Class average: {class_avg:.2f}")


def search_student(students):
    if not students:
        print("No student records available.")
        return
    q = input("Enter name to search (case-insensitive): ").strip()
    if not q:
        return
    results = [s for s in students if q.lower() in s['name'].lower()]
    if not results:
        print("No matching students found.")
        return
    display_students(results)


def main():
    students = load_records(DATA_FILE)
    print("Student Grade Calculator")
    print(f"Loaded {len(students)} record(s) from {DATA_FILE}.")

    menu = (
        "\nMenu:\n"
        "1) Add New student(s)\n"
        "2) Display all students\n"
        "3) Search student by name\n"
        "4) Class statistics\n"
        "5) Save records\n"
        "Press ESC at this menu to exit immediately.\n"
        "Select option: "
    )

    while True:
        print(menu, end='', flush=True)
        ch = get_single_key()
        print()  # newline after keypress
        if ch == '\x1b':
            print("ESC pressed. Exiting and saving records...")
            save_records(DATA_FILE, students)
            break
        if ch == '1':
            add_student(students)
        elif ch == '2':
            display_students(students)
        elif ch == '3':
            search_student(students)
        elif ch == '4':
            class_statistics(students)
        elif ch == '5':
            save_records(DATA_FILE, students)
        else:
            print("Invalid choice. Press 1-5 or ESC to exit.")


if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print("\nInterrupted. Saving records before exit...")
        try:
            save_records(DATA_FILE, load_records(DATA_FILE))
        except Exception:
            pass
