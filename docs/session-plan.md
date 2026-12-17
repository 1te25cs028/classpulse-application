# Session Plan: AI-Assisted Software Development

3rd-semester B.Tech CS, 18 and 19 December 2026. 10 contact hours. Pairs throughout, about 80% hands-on.

## Changes from the original syllabus
- No SKL4 in the syllabus (jumps from SKL3 to SKL5). Security is covered as a 30-minute audit inside the Day 2 mini-project.
- React dropped. Plain HTML and JavaScript with `fetch`, Flask and SQLite.
- Auth kept simple: hashed passwords and a basic login. No JWT.
- One stack: Python, pytest, Flask, SQLite.

## Pre-work
- Install VS Code and Python. Sign in to GitHub inside VS Code to activate Copilot.
- Copilot Free has monthly usage limits and setup has changed over time. Test on a fresh install the night before.
- Survey link shared at the start of Day 1.

## Day 1: Use AI, then don't trust it blindly

### 9:00-11:00, Foundations
- 0:00-0:10 Share the form link. While students fill it in, ask who uses ChatGPT or Gemini for coding and what annoys them. Write the answers on the board.
- 0:10-0:25 **The Copy-Paste Relay** (`day1/01-copy-paste-relay/`). Chatbot vs in-editor assistant on the same broken project.
- 0:25-0:40 Setup check. Sign in to Copilot in VS Code, run one test prompt. Cap at 15 minutes. Helper students for anyone stuck.
- 0:40-1:05 Short talk: how LLMs work, what they get right and wrong.
- 1:05-1:45 **Hallucination Hunt**, team game (`docs/hallucination-types.md`).
- 1:45-2:00 Licensing, privacy, "never paste secrets".

### 11:30-1:00, Class Wrapped, levels 1 to 3
- Git basics for 10 minutes, scaled to the survey's Git score.
- Pairs do Load, Clean and Question, with a commit after each level.

### 2:00-4:00, Build, test, review
- 2:00-2:30 Levels 4 and 5: classes and the Wrapped summary.
- 2:30-3:30 Testing the same code: pytest for the cleaning function, "break the AI", coverage, one Hypothesis property test.
- 3:30-4:00 Code review swap, then the Day 1 assessment checklist.

## Day 2: Build a real app

### 9:00-11:00, Backend and frontend
- Live-code a small Flask API (`/students` GET and POST) for 20 minutes. Students build their own.
- Add a basic HTML page that calls the API.

### 11:30-1:00, Database, auth, tooling
- SQLite CRUD and a login with password hashing.
- Test with Postman or Thunder Client.
- Push to GitHub. Provide a ready-made GitHub Actions file that runs pytest.

### 2:00-4:00, Mini-project and demos
- Checkpoints at 2:30 and 3:15.
- Security round (30 minutes): attack each other's apps with a SQL injection attempt and a weak-password check, then fix.
- 3-minute demos or a gallery walk.

## Interaction habits
- Polls ("will this code pass?") before running anything.
- An "AI got it wrong" wall.
- Try for 5 minutes alone before asking for help.
- Each student keeps a short AI usage log (prompt, result, what they changed).

## Assessment
Map the 100 marks to checkpoints so most are earned during the session. Viva questions can come from the usage log.
