from gradebook import Assignment, GradeBook, GradeCategory


def seed_data(gradebook: GradeBook) -> None:
    # Student 1: Alice
    gradebook.add_student("S001", "Alice Johnson")
    gradebook.enroll_in_course("S001", "Math 101", credit_hours=3)
    gradebook.enroll_in_course("S001", "History 201", credit_hours=4)

    # Math 101 assignments for Alice
    gradebook.add_assignment(
        "S001",
        "Math 101",
        Assignment("HW1", points_earned=18, points_possible=20, category=GradeCategory.HOMEWORK),
    )
    gradebook.add_assignment(
        "S001",
        "Math 101",
        Assignment("HW2", points_earned=16, points_possible=20, category=GradeCategory.HOMEWORK),
    )
    gradebook.add_assignment(
        "S001",
        "Math 101",
        Assignment("Quiz1", points_earned=9, points_possible=10, category=GradeCategory.QUIZZES),
    )
    gradebook.add_assignment(
        "S001",
        "Math 101",
        Assignment("Midterm", points_earned=84, points_possible=100, category=GradeCategory.MIDTERM),
    )
    # Final exam not yet taken; FINAL_EXAM category has no assignments and will be excluded

    # History 201 assignments for Alice
    gradebook.add_assignment(
        "S001",
        "History 201",
        Assignment("HW1", points_earned=15, points_possible=20, category=GradeCategory.HOMEWORK),
    )
    gradebook.add_assignment(
        "S001",
        "History 201",
        Assignment("Quiz1", points_earned=18, points_possible=20, category=GradeCategory.QUIZZES),
    )
    gradebook.add_assignment(
        "S001",
        "History 201",
        Assignment("Midterm", points_earned=78, points_possible=100, category=GradeCategory.MIDTERM),
    )
    gradebook.add_assignment(
        "S001",
        "History 201",
        Assignment("Final", points_earned=88, points_possible=100, category=GradeCategory.FINAL_EXAM),
    )

    # Student 2: Bob
    gradebook.add_student("S002", "Bob Smith")
    gradebook.enroll_in_course("S002", "Math 101", credit_hours=3)
    gradebook.enroll_in_course("S002", "Physics 150", credit_hours=4)
    gradebook.enroll_in_course("S002", "Art 110", credit_hours=2)

    # Math 101 assignments for Bob (including a missing assignment scored as zero)
    gradebook.add_assignment(
        "S002",
        "Math 101",
        Assignment("HW1", points_earned=10, points_possible=20, category=GradeCategory.HOMEWORK),
    )
    gradebook.add_assignment(
        "S002",
        "Math 101",
        Assignment("HW2", points_earned=0, points_possible=20, category=GradeCategory.HOMEWORK),
    )
    gradebook.add_assignment(
        "S002",
        "Math 101",
        Assignment("Quiz1", points_earned=6, points_possible=10, category=GradeCategory.QUIZZES),
    )
    gradebook.add_assignment(
        "S002",
        "Math 101",
        Assignment("Midterm", points_earned=65, points_possible=100, category=GradeCategory.MIDTERM),
    )
    gradebook.add_assignment(
        "S002",
        "Math 101",
        Assignment("Final", points_earned=70, points_possible=100, category=GradeCategory.FINAL_EXAM),
    )

    # Physics 150 assignments for Bob (no quizzes yet, category will be excluded)
    gradebook.add_assignment(
        "S002",
        "Physics 150",
        Assignment("HW1", points_earned=18, points_possible=20, category=GradeCategory.HOMEWORK),
    )
    gradebook.add_assignment(
        "S002",
        "Physics 150",
        Assignment("Midterm", points_earned=72, points_possible=100, category=GradeCategory.MIDTERM),
    )
    gradebook.add_assignment(
        "S002",
        "Physics 150",
        Assignment("Final", points_earned=80, points_possible=100, category=GradeCategory.FINAL_EXAM),
    )

    # Art 110 assignments for Bob (lighter course)
    gradebook.add_assignment(
        "S002",
        "Art 110",
        Assignment("HW1", points_earned=20, points_possible=20, category=GradeCategory.HOMEWORK),
    )
    gradebook.add_assignment(
        "S002",
        "Art 110",
        Assignment("Final Project", points_earned=45, points_possible=50, category=GradeCategory.FINAL_EXAM),
    )

    # Student 3: Carol
    gradebook.add_student("S003", "Carol Lee")
    gradebook.enroll_in_course("S003", "History 201", credit_hours=4)
    gradebook.enroll_in_course("S003", "Computer Sci 101", credit_hours=3)

    # History 201 assignments for Carol
    gradebook.add_assignment(
        "S003",
        "History 201",
        Assignment("HW1", points_earned=12, points_possible=20, category=GradeCategory.HOMEWORK),
    )
    gradebook.add_assignment(
        "S003",
        "History 201",
        Assignment("Quiz1", points_earned=14, points_possible=20, category=GradeCategory.QUIZZES),
    )
    # No midterm or final yet; those categories excluded

    # Computer Sci 101 assignments for Carol
    gradebook.enroll_in_course("S003", "PE 101", credit_hours=1)
    gradebook.add_assignment(
        "S003",
        "Computer Sci 101",
        Assignment("HW1", points_earned=25, points_possible=25, category=GradeCategory.HOMEWORK),
    )
    gradebook.add_assignment(
        "S003",
        "Computer Sci 101",
        Assignment("Quiz1", points_earned=9, points_possible=10, category=GradeCategory.QUIZZES),
    )
    gradebook.add_assignment(
        "S003",
        "Computer Sci 101",
        Assignment("Midterm", points_earned=88, points_possible=100, category=GradeCategory.MIDTERM),
    )
    gradebook.add_assignment(
        "S003",
        "Computer Sci 101",
        Assignment("Final", points_earned=92, points_possible=100, category=GradeCategory.FINAL_EXAM),
    )

    # PE 101 for Carol: almost no graded work yet (tests category exclusion)
    gradebook.add_assignment(
        "S003",
        "PE 101",
        Assignment("Participation", points_earned=10, points_possible=10, category=GradeCategory.HOMEWORK),
    )


def run_demo() -> None:
    gradebook = GradeBook()
    seed_data(gradebook)

    # Show transcript for each student
    for student_id in ["S001", "S002", "S003"]:
        print(gradebook.generate_transcript(student_id))
        print()


if __name__ == "__main__":
    run_demo()

