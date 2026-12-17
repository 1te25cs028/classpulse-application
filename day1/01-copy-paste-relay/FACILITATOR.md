# Facilitator Guide: The Copy-Paste Relay

**Goal:** Show why an AI assistant inside the editor beats a browser chatbot for project work, and keep the demo honest.
**Time:** about 15 minutes. **Do not hand out this file or the `solution/` folder.**

## Setup (before class)
- Give both volunteers a copy of `project/`, opened in VS Code. Check `python main.py` runs on the machine.
- Volunteer A uses a browser chatbot (ChatGPT, Gemini, or similar). They must *not* open the project in a Copilot-enabled VS Code window.
- Volunteer B uses Copilot Chat in VS Code with the project folder open.
- Show both screens side by side. Have a student count the steps (copy, paste, edit, run).

## The three bugs (hidden, found one at a time)

| Stage | What students see | Root cause | Where |
|-------|-------------------|-----------|-------|
| 1 | `KeyError: 'sleep'` in `utils.py` | `config.py` says `"sleep"`, but the CSV column is `sleep_hours` | `config.py` + `data.csv` |
| 2 | `TypeError: object of type 'NoneType' has no len()` | `clean_rows()` never returns `cleaned` | `utils.py` |
| 3 | No error. Prints `Average sleep: 4.9 hours` (should be `6.6`) | Divides by all rows instead of valid rows | `main.py` |

Stage 1 is the key moment: the traceback points at `utils.py`, but the fix is in `config.py`, and only by seeing the CSV header can anyone know the right column name.
Stage 3 is the teaching moment about trust: nothing crashes, so nobody is prompted to look. Only someone who knows the expected answer (6.6) will notice.

## Running it
1. Both volunteers start together. Stop at "Rows loaded / Valid rows / Average sleep: 6.6 hours".
2. Narrate what each is doing. Count steps aloud.
3. When someone gets to `4.9`, ask the room: *"Is this right? How would you know?"*

## Debrief questions
- Where did Volunteer A lose time? (Copying, pasting, missing files, wrong guesses about the CSV.)
- What did the assistant need to see to fix stage 1? (Three files, not one.)
- Did either tool catch stage 3 without being told the expected answer? Why not?
- When would the chatbot be the better choice? (Explaining a concept, comparing approaches, no project open.)

## If the chatbot wins
That is fine, and worth saying out loud. If Volunteer A pasted all four files at once, the gap closes. Point out that this is exactly the work an in-editor assistant does automatically, and that the chatbot works only as well as the context you give it.

## Scoring (optional)
Time to reach `6.6` and number of copy-paste steps. Do not announce a "winner" until stage 3 is verified.
