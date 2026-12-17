import csv

from config import CSV_PATH, SLEEP_COLUMN, MIN_SLEEP, MAX_SLEEP


def load_rows(path=CSV_PATH):
    """Read the survey CSV and return a list of row dictionaries."""
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def clean_rows(rows):
    """Keep only rows with a valid sleep value (between MIN_SLEEP and MAX_SLEEP).

    The sleep value is converted to a float.
    """
    cleaned = []
    for row in rows:
        raw = row[SLEEP_COLUMN].strip()
        if not raw:
            continue
        hours = float(raw)
        if MIN_SLEEP <= hours <= MAX_SLEEP:
            row[SLEEP_COLUMN] = hours
            cleaned.append(row)
    return cleaned
