"""Exam planner tools. Run one like this:

    python3 tools.py exam_schedule
    python3 tools.py subject_difficulty Arun
    python3 tools.py make_plan Arun 2027-01-01
"""

import json
import sys
from datetime import date
from html import escape
from pathlib import Path

from planner import DAYS_NEEDED, build_plan

FOLDER = Path(__file__).parent
DATA = json.loads((FOLDER / "data.json").read_text())


def exam_dates():
    """Return {subject: date}."""
    return {s: date.fromisoformat(d) for s, d in DATA["exams"].items()}


def format_day(day):
    """Example: Friday 01 Jan 2027"""
    return day.strftime("%A %d %b %Y")


def get_student(name):
    """Return the student's difficulty list, or stop with a message."""
    if name not in DATA["students"]:
        sys.exit(f"Unknown student: {name}. Choose from: {', '.join(DATA['students'])}")
    return DATA["students"][name]


def exam_schedule():
    for subject, day in sorted(exam_dates().items(), key=lambda item: item[1]):
        print(f"{format_day(day)}  {subject}")


def subject_difficulty(name):
    for subject, level in get_student(name).items():
        print(f"{subject}: {level}, study days needed: {DAYS_NEEDED[level]}")


def make_plan(name, start_text):
    difficulty = get_student(name)
    try:
        start = date.fromisoformat(start_text)
    except ValueError:
        sys.exit(f"Bad date: {start_text}. Use YYYY-MM-DD, for example 2027-01-01")

    plan, missed = build_plan(exam_dates(), difficulty, start)
    if not plan:
        sys.exit("There are no exams on or after that date.")

    rows = [(format_day(day), task) for day, task in plan]
    warnings = [
        f"Warning: not enough time for {subject}. {days} study day(s) do not fit."
        for subject, days in missed.items()
    ]

    print(f"Study plan for {name}")
    for day, task in rows:
        print(f"{day}  {task}")
    for warning in warnings:
        print(warning)

    save_page(name, rows, warnings)
    print("Saved to index.html")


def save_page(name, rows, warnings):
    """Write the plan as a simple web page."""
    table = "\n".join(
        f"<tr><td>{escape(day)}</td><td>{escape(task)}</td></tr>" for day, task in rows
    )
    notes = "\n".join(f"<p><strong>{escape(w)}</strong></p>" for w in warnings)
    page = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Study plan for {escape(name)}</title>
<style>
  body {{ font-family: sans-serif; margin: 2em; }}
  table {{ border-collapse: collapse; }}
  th, td {{ border: 1px solid #999; padding: 6px 12px; text-align: left; }}
</style>
</head>
<body>
<h1>Study plan for {escape(name)}</h1>
{notes}
<table>
<tr><th>Day</th><th>Task</th></tr>
{table}
</table>
</body>
</html>
"""
    (FOLDER / "index.html").write_text(page, encoding="utf-8")


# Tool name -> (function, the arguments it needs)
TOOLS = {
    "exam_schedule": (exam_schedule, []),
    "subject_difficulty": (subject_difficulty, ["NAME"]),
    "make_plan": (make_plan, ["NAME", "START_DATE"]),
}


def main():
    command, *args = sys.argv[1:] or [""]
    if command in TOOLS:
        function, needed = TOOLS[command]
        if len(args) == len(needed):
            function(*args)
            return

    print("Usage:")
    for tool, (_, needed) in TOOLS.items():
        print(" ", "python3 tools.py", tool, *needed)
    sys.exit(1)


if __name__ == "__main__":
    main()
