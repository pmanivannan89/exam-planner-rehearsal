"""The planning rules."""

from datetime import timedelta

DAYS_NEEDED = {"hard": 3, "medium": 2, "easy": 1}
SUNDAY = 6  # date.weekday() counts from Monday = 0


def build_plan(exams, difficulty, start):
    """Plan each day from start to the last exam.

    exams:      {"Maths": date, ...}
    difficulty: {"Maths": "hard", ...}

    Returns (plan, missed):
    plan   is a list of (date, task)
    missed is {subject: study days that did not fit}
    """
    # Exams that are still ahead, nearest first
    subjects = sorted((s for s in exams if exams[s] >= start), key=exams.get)
    days_left = {s: DAYS_NEEDED[difficulty[s]] for s in subjects}

    plan = []
    day = start
    while subjects and day <= exams[subjects[-1]]:
        exams_today = [s for s in subjects if exams[s] == day]

        if exams_today:
            task = "Exam: " + ", ".join(exams_today)
        elif day.weekday() == SUNDAY:
            task = "Rest day"
        else:
            task = "Free day"
            # Study the first unfinished subject whose exam is still to come
            for subject in subjects:
                if exams[subject] > day and days_left[subject] > 0:
                    task = "Study " + subject
                    days_left[subject] -= 1
                    break

        plan.append((day, task))
        day += timedelta(days=1)

    missed = {s: n for s, n in days_left.items() if n > 0}
    return plan, missed
