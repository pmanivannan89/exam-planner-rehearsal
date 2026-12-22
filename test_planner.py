"""Tests for the exam study planner."""

import unittest

from planner import make_study_plan


class TestSundayRule(unittest.TestCase):
    def test_no_study_on_sunday(self):
        exams = {
            "Maths": "2027-01-04",
            "Python": "2027-01-06",
            "English": "2027-01-08",
        }
        difficulties = {
            "Maths": "easy",
            "Python": "hard",
            "English": "medium",
        }

        plan, _ = make_study_plan(exams, difficulties, "2027-01-01")
        sundays = [item for item in plan if item["weekday"] == "Sunday"]

        self.assertTrue(sundays, "Expected the plan to include a Sunday.")
        for item in sundays:
            self.assertNotEqual(
                item["kind"],
                "study",
                f"Should not study on Sunday ({item['date']}), got: {item['activity']}",
            )


if __name__ == "__main__":
    unittest.main()
