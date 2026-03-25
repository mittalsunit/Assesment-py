from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Optional, Tuple


class GradeCategory(str, Enum):
    HOMEWORK = "HOMEWORK"
    QUIZZES = "QUIZZES"
    MIDTERM = "MIDTERM"
    FINAL_EXAM = "FINAL_EXAM"


CATEGORY_DEFAULT_WEIGHTS: Dict[GradeCategory, float] = {
    GradeCategory.HOMEWORK: 20.0,
    GradeCategory.QUIZZES: 20.0,
    GradeCategory.MIDTERM: 25.0,
    GradeCategory.FINAL_EXAM: 35.0,
}


@dataclass
class Assignment:
    name: str
    points_earned: float
    points_possible: float
    category: GradeCategory

    def percentage(self) -> float:
        if self.points_possible <= 0:
            return 0.0
        return max(0.0, (self.points_earned / self.points_possible) * 100.0)


@dataclass
class Course:
    course_name: str
    credit_hours: int
    categories: Dict[GradeCategory, float] = field(default_factory=lambda: CATEGORY_DEFAULT_WEIGHTS.copy())
    assignments: List[Assignment] = field(default_factory=list)

    def __post_init__(self) -> None:
        # Ensure category weights sum to 100 (within rounding tolerance)
        total_weight = sum(self.categories.values())
        if abs(total_weight - 100.0) > 1e-6:
            raise ValueError("Category weights must sum to 100%")

    def add_assignment(self, assignment: Assignment) -> None:
        if assignment.category not in self.categories:
            raise ValueError(f"Category {assignment.category} not defined for this course")
        if assignment.points_possible <= 0:
            raise ValueError("pointsPossible must be positive")
        # Missing assignments can be represented by points_earned = 0
        if assignment.points_earned < 0:
            raise ValueError("pointsEarned cannot be negative")
        self.assignments.append(assignment)

    def _assignments_in_category(self, category: GradeCategory) -> List[Assignment]:
        return [a for a in self.assignments if a.category == category]

    def get_category_average(self, category: GradeCategory) -> Optional[float]:
        """
        Returns the average percentage (0-100) for a category,
        or None if there are no assignments in that category.
        """
        relevant = self._assignments_in_category(category)
        if not relevant:
            return None

        total_earned = sum(a.points_earned for a in relevant)
        total_possible = sum(a.points_possible for a in relevant)
        if total_possible <= 0:
            return 0.0
        return max(0.0, (total_earned / total_possible) * 100.0)

    def get_final_percentage(self) -> float:
        """
        Compute the final percentage using weighted categories.
        Categories with no assignments are excluded and weights
        are renormalized across categories that have assignments.
        """
        weighted_sum = 0.0
        used_weight = 0.0

        for category, weight in self.categories.items():
            avg = self.get_category_average(category)
            if avg is None:
                # Category with no assignments is excluded
                continue
            weighted_sum += avg * weight
            used_weight += weight

        if used_weight <= 0.0:
            # No graded work yet; treat as 0
            return 0.0

        # Renormalize to the portion of weights that had grades
        return weighted_sum / used_weight

    def get_letter_grade(self) -> str:
        pct = self.get_final_percentage()
        if pct >= 90.0:
            return "A"
        if pct >= 80.0:
            return "B"
        if pct >= 70.0:
            return "C"
        if pct >= 60.0:
            return "D"
        return "F"

    def get_gpa_points(self) -> float:
        letter = self.get_letter_grade()
        mapping = {"A": 4.0, "B": 3.0, "C": 2.0, "D": 1.0, "F": 0.0}
        return mapping[letter]


@dataclass
class Student:
    student_id: str
    name: str
    courses: List[Course] = field(default_factory=list)

    def get_course(self, course_name: str) -> Course:
        for course in self.courses:
            if course.course_name == course_name:
                return course
        raise ValueError(f"Course {course_name} not found for student {self.student_id}")


class GradeBook:
    def __init__(self) -> None:
        self.students: Dict[str, Student] = {}

    def add_student(self, student_id: str, name: str) -> Student:
        if student_id in self.students:
            raise ValueError(f"Student {student_id} already exists")
        student = Student(student_id=student_id, name=name)
        self.students[student_id] = student
        return student

    def _get_student(self, student_id: str) -> Student:
        if student_id not in self.students:
            raise ValueError(f"Student {student_id} does not exist")
        return self.students[student_id]

    def enroll_in_course(self, student_id: str, course_name: str, credit_hours: int) -> Course:
        if credit_hours <= 0:
            raise ValueError("creditHours must be positive")
        student = self._get_student(student_id)
        # Prevent duplicate enrollment in same course name
        for course in student.courses:
            if course.course_name == course_name:
                raise ValueError(f"Student {student_id} already enrolled in course {course_name}")
        course = Course(course_name=course_name, credit_hours=credit_hours)
        student.courses.append(course)
        return course

    def add_assignment(self, student_id: str, course_name: str, assignment: Assignment) -> None:
        student = self._get_student(student_id)
        course = student.get_course(course_name)
        course.add_assignment(assignment)

    def get_category_average(
        self, student_id: str, course_name: str, category: GradeCategory
    ) -> Optional[float]:
        student = self._get_student(student_id)
        course = student.get_course(course_name)
        return course.get_category_average(category)

    def get_course_grade(self, student_id: str, course_name: str) -> Tuple[float, str]:
        student = self._get_student(student_id)
        course = student.get_course(course_name)
        pct = course.get_final_percentage()
        letter = course.get_letter_grade()
        return pct, letter

    def calculate_gpa(self, student_id: str) -> float:
        student = self._get_student(student_id)
        if not student.courses:
            return 0.0

        total_points = 0.0
        total_credits = 0
        for course in student.courses:
            gpa_points = course.get_gpa_points()
            total_points += gpa_points * course.credit_hours
            total_credits += course.credit_hours

        if total_credits == 0:
            return 0.0
        return total_points / total_credits

    def generate_transcript(self, student_id: str) -> str:
        student = self._get_student(student_id)

        lines: List[str] = []
        lines.append(f"Transcript for {student.name} (ID: {student.student_id})")
        lines.append("-" * 60)
        lines.append(f"{'Course':20} {'Cred':>4} {'Percent':>8} {'Grade':>6} {'GPA Pts':>8}")
        lines.append("-" * 60)

        for course in student.courses:
            pct = course.get_final_percentage()
            letter = course.get_letter_grade()
            gpa_points = course.get_gpa_points()
            lines.append(
                f"{course.course_name:20} {course.credit_hours:4d} {pct:8.2f} {letter:6} {gpa_points:8.2f}"
            )

        gpa = self.calculate_gpa(student_id)
        lines.append("-" * 60)
        lines.append(f"Cumulative GPA: {gpa:.2f}")
        return "\n".join(lines)

