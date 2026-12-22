"""Planning rules for the exam study planner."""

from datetime import date, timedelta

STUDY_DAYS = {
    "hard": 3,
    "medium": 2,
    "easy": 1,
}


def make_study_plan(exams, difficulties, start_date_text):
    """Build a day-by-day study plan and a list of warnings.

    Rules:
    - One subject each day, and no study on an exam day.
    - No study on Sundays.
    - Start with the nearest exam. Finish one subject before starting the next.
    - A hard subject needs 3 study days, medium needs 2, easy needs 1.
    """
    start_date = date.fromisoformat(start_date_text)

    # Sort exams from nearest date to latest date.
    sorted_exams = sorted(
        (date.fromisoformat(exam_date), subject)
        for subject, exam_date in exams.items()
    )

    if not sorted_exams:
        return [], []

    # Map each exam date to the subjects tested on that day.
    exams_by_date = {}
    for exam_date, subject in sorted_exams:
        exams_by_date.setdefault(exam_date, []).append(subject)

    # Track how many study days each subject needs and has left.
    total_days = {}
    remaining = {}
    for _, subject in sorted_exams:
        level = difficulties[subject].lower()
        days_needed = STUDY_DAYS[level]
        total_days[subject] = days_needed
        remaining[subject] = days_needed

    plan = []
    last_exam_date = sorted_exams[-1][0]
    current_date = start_date

    while current_date <= last_exam_date:
        weekday = current_date.strftime("%A")

        # Rule 1: No study on an exam day.
        if current_date in exams_by_date:
            subjects = ", ".join(exams_by_date[current_date])
            plan.append({
                "date": current_date,
                "weekday": weekday,
                "activity": f"{subjects} exam",
                "note": "Exam day",
                "kind": "exam",
            })
        # Rule 2: No study on Sundays.
        elif weekday == "Sunday":
            plan.append({
                "date": current_date,
                "weekday": weekday,
                "activity": "Rest day",
                "note": "Sunday",
                "kind": "free",
            })
        else:
            # Rule 3: Pick the nearest upcoming exam that still needs study days.
            chosen_subject = None
            for exam_date, subject in sorted_exams:
                if exam_date > current_date and remaining[subject] > 0:
                    chosen_subject = subject
                    break

            if chosen_subject is not None:
                remaining[chosen_subject] -= 1
                done = total_days[chosen_subject] - remaining[chosen_subject]
                total = total_days[chosen_subject]
                plan.append({
                    "date": current_date,
                    "weekday": weekday,
                    "activity": f"Study {chosen_subject}",
                    "note": f"Day {done} of {total}",
                    "kind": "study",
                })
            else:
                plan.append({
                    "date": current_date,
                    "weekday": weekday,
                    "activity": "Free day",
                    "note": "",
                    "kind": "free",
                })

        current_date += timedelta(days=1)

    # Report any subjects that ran out of days before their exam.
    warnings = []
    for exam_date, subject in sorted_exams:
        missing = remaining[subject]
        if missing > 0:
            day_word = "day" if missing == 1 else "days"
            date_text = exam_date.strftime("%d %b %Y")
            warnings.append(
                f"Not enough days before {subject} exam ({date_text}): "
                f"{missing} study {day_word} left out."
            )

    return plan, warnings
