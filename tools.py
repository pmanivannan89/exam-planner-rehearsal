"""Command-line tools for the exam planner."""

import html
import json
import sys
from datetime import date
from pathlib import Path

from planner import STUDY_DAYS, make_study_plan

BASE_DIR = Path(__file__).resolve().parent
DATA_FILE = BASE_DIR / "data.json"
HTML_FILE = BASE_DIR / "index.html"


def load_data():
    """Read exam schedule and student difficulties from data.json."""
    with DATA_FILE.open("r", encoding="utf-8") as file:
        return json.load(file)


def find_student(data, student_name):
    """Find a student by name (case-insensitive)."""
    for name, difficulties in data["students"].items():
        if name.lower() == student_name.lower():
            return name, difficulties

    available = ", ".join(data["students"])
    print(f"Student '{student_name}' not found. Choose one of: {available}")
    sys.exit(1)


def exam_schedule():
    """Print the exam schedule sorted by date."""
    data = load_data()
    sorted_exams = sorted(
        (date.fromisoformat(exam_date), subject)
        for subject, exam_date in data["exams"].items()
    )

    print("Exam Schedule:")
    for exam_date, subject in sorted_exams:
        print(f"- {exam_date.strftime('%A, %d %b %Y')}: {subject}")


def subject_difficulty(student_name):
    """Print how hard each subject is for a student."""
    data = load_data()
    name, difficulties = find_student(data, student_name)

    print(f"Subject Difficulty for {name}:")
    for subject in data["exams"]:
        level = difficulties[subject].lower()
        days = STUDY_DAYS[level]
        day_word = "day" if days == 1 else "days"
        print(f"- {subject}: {level} ({days} study {day_word})")


def save_html(student_name, start_date_text, plan, warnings):
    """Save the study plan as a simple HTML page in index.html."""
    rows = []
    for item in plan:
        date_text = html.escape(item["date"].strftime("%d %b %Y"))
        weekday = html.escape(item["weekday"])
        activity = html.escape(item["activity"])
        note = html.escape(item["note"])
        row_class = html.escape(item["kind"])
        rows.append(
            f'      <tr class="{row_class}">'
            f"<td>{date_text}</td>"
            f"<td>{weekday}</td>"
            f"<td>{activity}</td>"
            f"<td>{note}</td>"
            f"</tr>"
        )

    rows_html = "\n".join(rows)
    if not rows_html:
        rows_html = '      <tr><td colspan="4">All exams are before the start date.</td></tr>'

    warnings_html = ""
    if warnings:
        items = "\n".join(f"      <li>{html.escape(msg)}</li>" for msg in warnings)
        warnings_html = f"""
  <div class="warnings">
    <h2>Notes</h2>
    <ul>
{items}
    </ul>
  </div>"""

    page = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>Exam Plan for {html.escape(student_name)}</title>
  <style>
    body {{
      font-family: sans-serif;
      max-width: 720px;
      margin: 40px auto;
      padding: 0 16px;
      color: #222;
    }}
    h1 {{
      margin-bottom: 4px;
    }}
    .subtitle {{
      color: #555;
      margin-top: 0;
    }}
    table {{
      width: 100%;
      border-collapse: collapse;
      margin-top: 20px;
    }}
    th, td {{
      text-align: left;
      padding: 10px 12px;
      border-bottom: 1px solid #ddd;
    }}
    th {{
      background: #f0f0f0;
    }}
    tr.exam {{
      background: #fff3cd;
      font-weight: bold;
    }}
    tr.free {{
      color: #666;
    }}
    .warnings {{
      margin-top: 24px;
      padding: 12px 16px;
      background: #fdecea;
      border-left: 4px solid #c62828;
    }}
    .warnings h2 {{
      margin: 0 0 8px;
      font-size: 16px;
    }}
    .warnings ul {{
      margin: 0;
      padding-left: 20px;
    }}
  </style>
</head>
<body>
  <h1>Exam Plan for {html.escape(student_name)}</h1>
  <p class="subtitle">Starting {html.escape(start_date_text)}</p>
  <table>
    <thead>
      <tr>
        <th>Date</th>
        <th>Weekday</th>
        <th>Plan</th>
        <th>Details</th>
      </tr>
    </thead>
    <tbody>
{rows_html}
    </tbody>
  </table>{warnings_html}
</body>
</html>
"""
    HTML_FILE.write_text(page, encoding="utf-8")


def make_plan(student_name, start_date_text):
    """Create, print, and save a student's exam study plan."""
    data = load_data()
    name, difficulties = find_student(data, student_name)

    try:
        date.fromisoformat(start_date_text)
    except ValueError:
        print(f"Invalid date '{start_date_text}'. Use YYYY-MM-DD (for example: 2027-01-01).")
        sys.exit(1)

    plan, warnings = make_study_plan(data["exams"], difficulties, start_date_text)

    print(f"Exam Plan for {name} (starting {start_date_text}):")
    if not plan:
        print("- All exams are before the start date.")
    for item in plan:
        date_text = item["date"].strftime("%d %b %Y")
        note = f" ({item['note']})" if item["note"] else ""
        print(f"- {item['weekday']}, {date_text}: {item['activity']}{note}")

    if warnings:
        print("\nNotes:")
        for message in warnings:
            print(f"- {message}")

    save_html(name, start_date_text, plan, warnings)
    print(f"\nSaved web page to {HTML_FILE.name}")


def main():
    args = sys.argv[1:]

    if len(args) == 1 and args[0] == "exam_schedule":
        exam_schedule()
    elif len(args) == 2 and args[0] == "subject_difficulty":
        subject_difficulty(args[1])
    elif len(args) == 3 and args[0] == "make_plan":
        make_plan(args[1], args[2])
    else:
        print("Usage:")
        print("  python3 tools.py exam_schedule")
        print("  python3 tools.py subject_difficulty <student>")
        print("  python3 tools.py make_plan <student> <YYYY-MM-DD>")
        sys.exit(1)


if __name__ == "__main__":
    main()
