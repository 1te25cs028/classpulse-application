# Class Survey Questions (Google Form)

Anonymous. Only group results are shown. No nickname or name field.

| # | Question | Answer type | Notes |
|---|----------|-------------|-------|
| 1 | Section | Multiple choice: 7 / 8 / 9 | |
| 2 | Hours of sleep last night | Short answer (number) | Expect "6 hrs", "around 7" |
| 3 | Chai, coffee or neither | Multiple choice | |
| 4 | Biryani, dosa or pizza, if you could only eat one forever? | Multiple choice | |
| 5 | Favourite programming language | Short answer | Casing and spelling mess is useful |
| 6 | Python comfort, 1 to 5 | Linear scale | |
| 7 | Git familiarity, 1 to 5 | Linear scale | Check at 9:00 to calibrate the Git block |
| 8 | Do you already use AI tools for coding? | Multiple choice: Yes / Sometimes / No | |
| 9 | Daily screen time in hours | Short answer (number) | |
| 10 | Commute to college in minutes | Short answer (number) | |
| 11 | Favourite IPL team | Multiple choice or short answer | |
| 12 | Favourite singer | Short answer | Typos make a good cleaning task |
| 13 | How do you listen to music? | Checkboxes: Spotify, YouTube Music, Amazon Music, Apple Music, Other | Exports as a comma-separated cell |
| 14 | How many minutes did you listen to music in your most recent Wrapped (Spotify or YouTube Music)? Type 0 if you don't have one. | Short answer (number) | Convert hours to minutes if needed |

## Avoid
Grades, family, health, relationships, religion. Not needed, and they can make students uncomfortable.

## Seeded trap rows (optional)
Export the real responses on the morning of Day 1 and look at them for two minutes. Add seeds only if the data is too clean. Tell the class a few rows are deliberately fake.
- A blank cell
- An impossible value (25 hours of sleep)
- A duplicate row
- A trailing space ("Python ")

## Level plan for the Class Wrapped build
1. **Load it:** read the CSV with the `csv` module, print the row count.
2. **Clean it:** fix casing and spaces, drop duplicates, flag impossible values.
3. **Question it:** predict the answer first, then check. Example: which section sleeps the most?
4. **Model it:** build `Student` and `ClassReport` classes, refactor into functions.
5. **Wrapped:** print a fun "Class Wrapped 2026" summary and commit it.
6. **Bonus:** ask the AI for a chart. Is it right, or does it hide something?
