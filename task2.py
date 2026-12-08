class Student:
    def __init__(self, name, surname, gender):
        self.name = name
        self.surname = surname
        self.gender = gender
        self.finished_courses = []
        self.courses_in_progress = []
        self.grades = {}

    def __can_rate(self, lecturer, course) -> bool:
        return isinstance(lecturer, Lecturer) and course in self.courses_in_progress and course in lecturer.courses_attached

    def add_courses(self, course_name):
        self.finished_courses.append(course_name)

    def rate_lecture(self, lecturer, course, grade):
        if not self.__can_rate(lecturer, course):
            return 'Ошибка'

        lecturer.grades.setdefault(course, []).append(grade)
        return None


class Mentor:
    def __init__(self, name, surname):
        self._name = name
        self._surname = surname
        self.courses_attached = []


class Lecturer(Mentor):
    def __init__(self, name, surname):
        super().__init__(name, surname)
        self.grades = {}

class Reviewer(Mentor):
    def __can_rate(self, student, course) -> bool:
        return isinstance(student, Student) and course in self.courses_attached and course in student.courses_in_progress

    def rate_hw(self, student, course, grade):
        if not self.__can_rate(student, course):
            return 'Ошибка'

        student.grades.setdefault(course, []).append(grade)
        return None

def main():
    lecturer = Lecturer('Иван', 'Иванов')
    reviewer = Reviewer('Пётр', 'Петров')
    student = Student('Алёхина', 'Ольга', 'Ж')

    student.courses_in_progress += ['Python', 'Java']
    lecturer.courses_attached += ['Python', 'C++']
    reviewer.courses_attached += ['Python', 'C++']

    print(student.rate_lecture(lecturer, 'Python', 7))   # None
    print(student.rate_lecture(lecturer, 'Java', 8))     # Ошибка
    print(student.rate_lecture(lecturer, 'С++', 8))      # Ошибка
    print(student.rate_lecture(reviewer, 'Python', 6))   # Ошибка

    print(lecturer.grades)  # {'Python': [7]}

if __name__ == '__main__':
   main()