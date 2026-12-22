import unittest
from datetime import date

from planner import build_plan


class NoSundayStudyTest(unittest.TestCase):
    def test_sunday_is_a_rest_day(self):
        exams = {"Maths": date(2027, 1, 5)}
        difficulty = {"Maths": "hard"}  # needs 3 study days

        # 1 Jan 2027 is a Friday, so 3 Jan is a Sunday
        plan, missed = build_plan(exams, difficulty, date(2027, 1, 1))
        tasks = dict(plan)

        self.assertEqual(tasks[date(2027, 1, 3)], "Rest day")
        self.assertEqual(tasks[date(2027, 1, 4)], "Study Maths")
        self.assertEqual(missed, {})


if __name__ == "__main__":
    unittest.main()
