from abc import ABC, abstractmethod
from functools import total_ordering

class RatableMixin(ABC):
    @property
    @abstractmethod
    def available_courses(self):
        pass


    def __can_rate(self, target_user, course) -> bool:
        return (
            hasattr(target_user, 'available_courses')
            and hasattr(target_user, 'grades')
            and course in self.available_courses
            and course in target_user.available_courses
        )

    def _rate(self, target_user, course, grade):
        if not self.__can_rate(target_user, course):
            return 'Ошибка'

        target_user.grades.setdefault(course, []).append(grade)
        return None

@total_ordering
class GradableMixin:
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.grades = {}

    @property
    def average(self) -> float:
        all_grades = [grade for course_grades in self.grades.values() for grade in course_grades]
        return round(sum(all_grades) / len(all_grades), 1) if all_grades else 0

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, type(self)):
            return NotImplemented

        return self.average == other.average

    def __lt__(self, other):
        if not isinstance(other, type(self)):
            return NotImplemented

        return self.average < other.average


class Student(RatableMixin, GradableMixin):
    def __init__(self, name, surname, gender):
        super().__init__()
        self.name = name
        self.surname = surname
        self.gender = gender
        self.finished_courses = []
        self.courses_in_progress = []

    def __str__(self):
        return (
            f'Имя: {self.name}\n'
            f'Фамилия: {self.surname}\n'
            f'Средняя оценка за домашние задания: {super().average}\n'
            f'Курсы в процессе изучения: {', '.join(self.courses_in_progress)}\n'
            f'Завершенные курсы: {', '.join(self.finished_courses)}'
        )

    @property
    def available_courses(self):
        return self.courses_in_progress

    def add_courses(self, course_name):
        self.finished_courses.append(course_name)

    def rate_lecture(self, lecturer, course, grade):
        return super()._rate(lecturer, course, grade)

class Mentor:
    def __init__(self, name, surname):
        self._name = name
        self._surname = surname
        self.courses_attached = []

    @property
    def available_courses(self):
        return self.courses_attached

    def __str__(self):
        return f'Имя: {self._name}\nФамилия: {self._surname}'


class Lecturer(GradableMixin, Mentor):
    def __str__(self):
        return f'{super().__str__()}\nСредняя оценка за лекции: {super().average}'

class Reviewer(Mentor, RatableMixin):
    def rate_hw(self, student, course, grade):
        return super()._rate(student, course, grade)


def average_by_student(students: list[Student], course: str) -> float:
    all_grades = [
        grade
        for student in students
        for grade in student.grades.get(course, [])
    ]
    return round(sum(all_grades) / len(all_grades), 1) if all_grades else 0

def average_by_lecturer(lecturers: list[Lecturer], course: str) -> float:
    all_grades = [
        grade
        for lecture in lecturers
        for grade in lecture.grades.get(course, [])
    ]
    return round(sum(all_grades) / len(all_grades), 1) if all_grades else 0

def run_tests():
    lecturer1 = Lecturer('Иван', 'Иванов')
    lecturer1.courses_attached += ['Python', 'C++']

    lecturer2 = Lecturer('Мария', 'Смирнова')
    lecturer2.courses_attached += ['Python', 'Java']

    reviewer1 = Reviewer('Пётр', 'Петров')
    reviewer1.courses_attached += ['Python', 'C++']

    reviewer2 = Reviewer('Анна', 'Кузнецова')
    reviewer2.courses_attached += ['Java']

    student1 = Student('Ольга', 'Алёхина', 'Ж')
    student1.courses_in_progress += ['Python', 'Java']
    student1.add_courses('Введение в программирование')

    student2 = Student('Тим', 'Скольд', 'М')
    student2.courses_in_progress += ['Python', 'C++']

    assert student1.rate_lecture(lecturer1, 'Python', 9) is None
    assert student2.rate_lecture(lecturer1, 'Python', 10) is None
    assert student1.rate_lecture(lecturer2, 'Java', 8) is None
    assert student1.rate_lecture(lecturer1, 'Java', 8) == 'Ошибка'
    assert student1.rate_lecture(reviewer1, 'Python', 6) == 'Ошибка'  # type: ignore

    assert reviewer1.rate_hw(student1, 'Python', 10) is None
    assert reviewer2.rate_hw(student1, 'Java', 8) is None
    assert reviewer1.rate_hw(student2, 'Python', 7) is None
    assert reviewer1.rate_hw(student2, 'C++', 8) is None
    assert reviewer2.rate_hw(student2, 'Java', 9) == 'Ошибка'

    assert student1.average == 9.0
    assert student2.average == 7.5
    assert lecturer1.average == 9.5
    assert lecturer2.average == 8.0

    assert student1 > student2
    assert student2 < student1
    assert student1 != student2
    assert lecturer1 > lecturer2

    students = [student1, student2]
    students.sort() # type: ignore
    assert students == [student2, student1]

    assert average_by_student([student1, student2], 'Python') == 8.5
    assert average_by_student([student1, student2], 'Java') == 8.0
    assert average_by_student([student1, student2], 'Go') == 0

    assert average_by_lecturer([lecturer1, lecturer2], 'Python') == 9.5
    assert average_by_lecturer([lecturer1, lecturer2], 'Java') == 8.0

    assert 'Средняя оценка за домашние задания: 9.0' in str(student1)
    assert 'Средняя оценка за лекции: 9.5' in str(lecturer1)
    assert str(reviewer1) == 'Имя: Пётр\nФамилия: Петров'

    print('✅ Все тесты успешно пройдены!')

if __name__ == '__main__':
   run_tests()