# AI-Assisted Software Development Lab

Resources for a 2-day skill lab (18-19 December 2026) for 3rd-semester B.Tech Computer Science students.

## ClassPulse – Smart Class Survey Analytics

ClassPulse turns the class's real survey export into an interactive, local web dashboard. It includes response summaries, question charts, popularity rankings, anonymous preference cards, answer comparisons, data-backed insights, and a CSV cleaner. It does not call an AI service or generate survey responses.

The original survey remains at [`csv-parser/Class survey.csv`](csv-parser/Class%20survey.csv) and is never modified by the app. Student cards omit timestamps, sections, and numeric personal details. Share the cards thoughtfully: a rare combination of preferences can still be recognizable.

### Requirements and setup

- Python 3.10 or newer
- Internet access for the Chart.js and font CDNs used by the dashboard

From the repository root:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m classpulse.app
```

Open <http://127.0.0.1:5000> in a browser. The server binds to localhost and uses the checked-in class CSV by default.

### Try the features

1. **Overview:** check the response/question counts, missing cells, numeric averages, and computed class insights.
2. **Answer explorer:** choose a question and switch between donut and bar charts.
3. **Popularity leaderboard:** review the top answers and their share of non-blank responses.
4. **Response cards:** browse anonymous preference-only cards; timestamps and sections are not displayed.
5. **Class comparisons:** select two questions and compare answer combinations. Co-occurrence does not imply causation.
6. **Smart CSV cleaner:** upload a UTF-8 `.csv` export (up to 5 MB), inspect its analytics, and download a cleaned copy. The original file is not overwritten; blanks are kept, exact duplicate rows are removed, and whitespace plus known beverage/IPL aliases are normalized. Other free-text spellings are not fuzzy-matched.
7. **Restore original:** after uploading another CSV, use this button in the header to return to the checked-in class survey.

The uploaded file is analyzed in memory for the current browser view and is not saved to disk. Uploads require a header row and at least one response row; duplicate or blank headers and malformed rows are rejected.

### Tests

```powershell
python -m unittest discover -s tests -v
```

The tests cover the actual survey totals and beverage tie, anonymous profile fields, comparisons, CSV validation and cleaning, upload handling, and cleaned downloads.

### Classroom demo

Start the app before class and open the Overview. Ask classmates to predict the beverage winner, then show that Coffee and Neither are tied in the submitted data. Switch to programming languages and IPL teams, inspect the leaderboard, compare two questions, and open a few anonymous cards. Finally, upload a copy of the survey with a changed value or blank cell, inspect the cleaner, and download the cleaned copy to demonstrate that the original remains untouched.

## Other lab materials

```
docs/
  session-plan.md           Two-day plan, timings, changes from the syllabus
  hallucination-types.md    Hallucination categories for the game
survey/
  questions.md              Class survey (Google Form) and level plan
day1/
  01-copy-paste-relay/      Chatbot vs in-editor assistant opening demo
    FACILITATOR.md          Facilitation notes
    project/                Starter project
    solution/               Completed solution
classpulse/
  app.py                    Flask entry point and JSON API
  analytics.py              CSV validation, cleaning and analytics
  templates/                Responsive dashboard interface
  static/                   Chart interactions and styles
tests/
  test_classpulse.py        Focused analytics and endpoint tests
```

The Copy-Paste Relay starter project still uses Python 3.9 or newer and has no additional dependencies; ClassPulse uses Flask from `requirements.txt`.
