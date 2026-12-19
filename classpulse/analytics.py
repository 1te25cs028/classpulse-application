"""CSV loading, cleaning, and survey analytics for ClassPulse."""

from __future__ import annotations

import csv
import io
import math
import re
import statistics
from collections import Counter


MAX_COLUMNS = 100
MAX_ROWS = 10000
PRIVATE_HEADER_PARTS = ("timestamp", "email", "phone", "student id", "roll no", "roll number")
BEVERAGE_QUESTION = "Tea, coffee or neither"
PROGRAMMING_QUESTION = "Favourite programming language"
IPL_QUESTION = "Favourite IPL team"
SINGER_QUESTION = "Favourite singer"

_ALIASES = {
    BEVERAGE_QUESTION.casefold(): {
        "chai": "Tea",
        "tea": "Tea",
        "coffee": "Coffee",
        "neither": "Neither",
    },
    IPL_QUESTION.casefold(): {
        "csk": "CSK",
        "chennai super kings": "CSK",
        "rcb": "RCB",
        "royal challengers bangalore": "RCB",
        "royal challengers bengaluru": "RCB",
        "mi": "Mumbai Indians",
        "mumbai indians": "Mumbai Indians",
        "kkr": "KKR",
        "kolkata knight riders": "KKR",
        "dc": "Delhi Capitals",
        "delhi capitals": "Delhi Capitals",
        "pbks": "Punjab Kings",
        "punjab kings": "Punjab Kings",
        "srh": "Sunrisers Hyderabad",
        "sunrisers hyderabad": "Sunrisers Hyderabad",
        "gt": "Gujarat Titans",
        "gujarat titans": "Gujarat Titans",
        "lsg": "Lucknow Super Giants",
        "lucknow super giants": "Lucknow Super Giants",
        "rr": "Rajasthan Royals",
        "rajasthan royals": "Rajasthan Royals",
    },
    PROGRAMMING_QUESTION.casefold(): {
        "c": "C",
        "c++": "C++",
        "c#": "C#",
        "python": "Python",
        "py": "Python",
        "java": "Java",
        "javascript": "JavaScript",
        "typescript": "TypeScript",
        "rust": "Rust",
        "go": "Go",
    },
}


def _clean_space(value: str) -> str:
    return " ".join((value or "").split())


def _private_header(header: str) -> bool:
    normalized = _clean_space(header).casefold()
    return any(part in normalized for part in PRIVATE_HEADER_PARTS)


def _canonical_label(header: str, value: str, first_seen: dict[str, str]) -> str:
    cleaned = _clean_space(value)
    if not cleaned:
        return ""
    key = cleaned.casefold()
    alias = _ALIASES.get(header.casefold(), {}).get(key)
    if alias:
        return alias
    return first_seen.setdefault(key, cleaned)


def parse_csv_text(text: str) -> tuple[list[str], list[dict[str, str]]]:
    """Parse and validate a survey CSV without changing the source text."""
    try:
        reader = csv.DictReader(io.StringIO(text, newline=""), strict=True)
        raw_headers = reader.fieldnames
        if not raw_headers:
            raise ValueError("The CSV is empty or has no header row.")
        headers = [_clean_space(header or "") for header in raw_headers]
        if any(not header for header in headers):
            raise ValueError("Every column must have a non-empty header.")
        if len(headers) > MAX_COLUMNS:
            raise ValueError(f"CSV files may contain at most {MAX_COLUMNS} columns.")
        if len({header.casefold() for header in headers}) != len(headers):
            raise ValueError("Column headers must be unique (ignoring capitalization).")

        rows: list[dict[str, str]] = []
        for line_number, row in enumerate(reader, start=2):
            if None in row:
                raise ValueError(f"Row {line_number} has more values than the header.")
            if any(value is None for value in row.values()):
                raise ValueError(f"Row {line_number} has fewer values than the header.")
            if all(not _clean_space(value or "") for value in row.values()):
                continue
            rows.append({header: value or "" for header, value in zip(headers, row.values())})
            if len(rows) > MAX_ROWS:
                raise ValueError(f"CSV files may contain at most {MAX_ROWS} response rows.")
        if not rows:
            raise ValueError("The CSV has headers but no response rows.")
        return headers, rows
    except csv.Error as error:
        raise ValueError(f"Could not read the CSV: {error}") from error


def load_csv(path: str) -> tuple[list[str], list[dict[str, str]]]:
    with open(path, encoding="utf-8-sig", newline="") as source:
        return parse_csv_text(source.read())


def _question_headers(headers: list[str], rows: list[dict[str, str]]) -> list[str]:
    questions = []
    for header in headers:
        if _private_header(header):
            continue
        values = [_clean_space(row.get(header, "")) for row in rows]
        present = [value for value in values if value]
        if not present:
            questions.append(header)
            continue
        numeric = 0
        numeric_values = set()
        for value in present:
            try:
                parsed = float(value)
                numeric += 1
                numeric_values.add(parsed)
            except ValueError:
                pass
        # Keep small numeric scales available for exploration; omit continuous measures.
        if numeric / len(present) >= 0.8 and len(numeric_values) > 12:
            continue
        questions.append(header)
    return questions


def _answer_parts(header: str, value: str) -> list[str]:
    cleaned = _clean_space(value)
    if not cleaned:
        return []
    if "listen to music" in header.casefold():
        return [_clean_space(part) for part in re.split(r"[;,]", cleaned) if _clean_space(part)]
    return [cleaned]


def _question_distribution(header: str, rows: list[dict[str, str]]) -> dict:
    first_seen: dict[str, str] = {}
    counts: Counter[str] = Counter()
    answered = 0
    for row in rows:
        parts = _answer_parts(header, row.get(header, ""))
        if parts:
            answered += 1
        for part in parts:
            counts[_canonical_label(header, part, first_seen)] += 1
    denominator = answered or 1
    answers = [
        {
            "label": label,
            "count": count,
            "percentage": round(count / denominator * 100, 1),
        }
        for label, count in sorted(counts.items(), key=lambda item: (-item[1], item[0].casefold()))
    ]
    return {"key": header, "label": header, "total_answers": answered, "answers": answers}


def _duplicates(headers: list[str], rows: list[dict[str, str]]) -> int:
    seen = set()
    duplicates = 0
    for row in rows:
        record = tuple(row.get(header, "") for header in headers)
        if record in seen:
            duplicates += 1
        else:
            seen.add(record)
    return duplicates


def _summary_stats(headers: list[str], rows: list[dict[str, str]]) -> list[dict]:
    wanted = ("sleep", "python", "git")
    output = []
    for header in headers:
        normalized = header.casefold()
        if not any(term in normalized for term in wanted):
            continue
        values = []
        for row in rows:
            try:
                value = float(_clean_space(row.get(header, "")))
            except ValueError:
                continue
            if math.isfinite(value):
                values.append(value)
        if values:
            output.append({
                "label": header,
                "average": round(statistics.mean(values), 1),
                "count": len(values),
            })
    return output[:3]


def analyze_survey(headers: list[str], rows: list[dict[str, str]]) -> dict:
    question_headers = _question_headers(headers, rows)
    distributions = {header: _question_distribution(header, rows) for header in question_headers}
    leaderboard_fields = [
        header for header in (BEVERAGE_QUESTION, PROGRAMMING_QUESTION, IPL_QUESTION, SINGER_QUESTION)
        if header in distributions
    ]
    leaderboards = []
    insights = []
    for header in leaderboard_fields:
        distribution = distributions[header]
        answers = distribution["answers"]
        leaderboards.append({
            "question": header,
            "total_answers": distribution["total_answers"],
            "rankings": [
                {"rank": index + 1, **answer}
                for index, answer in enumerate(answers[:5])
            ],
        })
        if answers:
            top = answers[0]
            leaders = [item["label"] for item in answers if item["count"] == top["count"]]
            if len(leaders) > 1:
                if header == BEVERAGE_QUESTION:
                    top_text = (
                        f"{', '.join(leaders)} are tied for the beverage lead "
                        f"at {top['count']} selections each"
                    )
                else:
                    top_text = (
                        f"{', '.join(leaders)} tie for the top spot "
                        f"at {top['count']} selections each"
                    )
            else:
                top_text = (
                    f"{leaders[0]} leads with {top['count']} of "
                    f"{distribution['total_answers']} answered"
                )
            least_count = answers[-1]["count"]
            least = [item["label"] for item in answers if item["count"] == least_count]
            if len(least) > 1:
                least_text = (
                    f"{len(least)} answers tie for least common "
                    f"at {least_count} selection{'s' if least_count != 1 else ''} each"
                )
            else:
                least_text = (
                    f"{least[0]} is least common with {least_count} "
                    f"selection{'s' if least_count != 1 else ''}"
                )
            insights.append(f"{header}: {top_text}; {least_text}.")

    missing_answers = sum(
        not _clean_space(row.get(header, ""))
        for row in rows for header in headers
        if not _private_header(header)
    )
    profiles = []
    profile_fields = [header for header in leaderboard_fields]
    for index, row in enumerate(rows, start=1):
        favorites = {
            header: _canonical_label(header, row.get(header, ""), {})
            for header in profile_fields
        }
        if any(favorites.values()):
            profiles.append({"id": f"Response {index:02d}", "favorites": favorites})

    return {
        "stats": {
            "total_responses": len(rows),
            "question_count": sum(not _private_header(header) for header in headers),
            "missing_answers": missing_answers,
            "duplicate_records": _duplicates(headers, rows),
            "summary": _summary_stats(headers, rows),
        },
        "questions": list(distributions.values()),
        "leaderboards": leaderboards,
        "insights": insights,
        "profiles": profiles,
    }


def compare_answers(
    headers: list[str],
    rows: list[dict[str, str]],
    first: str,
    second: str,
) -> dict:
    questions = _question_headers(headers, rows)
    if first not in questions or second not in questions or first == second:
        raise ValueError("Choose two different survey questions to compare.")
    first_seen: dict[str, str] = {}
    second_seen: dict[str, str] = {}
    pairs: Counter[tuple[str, str]] = Counter()
    for row in rows:
        left = _answer_parts(first, row.get(first, ""))
        right = _answer_parts(second, row.get(second, ""))
        if left and right:
            pairs[(
                _canonical_label(first, left[0], first_seen),
                _canonical_label(second, right[0], second_seen),
            )] += 1
    results = [
        {"first": left, "second": right, "count": count}
        for (left, right), count in sorted(pairs.items(), key=lambda item: (-item[1], item[0]))
    ]
    return {
        "first": first,
        "second": second,
        "total_responses": sum(pairs.values()),
        "pairs": results[:20],
    }


def clean_survey(headers: list[str], rows: list[dict[str, str]]) -> tuple[str, dict]:
    """Normalize whitespace/casing aliases and remove exact duplicate records."""
    first_seen: dict[str, dict[str, str]] = {header: {} for header in headers}
    output_rows = []
    seen = set()
    duplicates_removed = 0
    normalized_cells = 0
    for row in rows:
        cleaned = {}
        for header in headers:
            original = row.get(header, "")
            normalized = _canonical_label(header, original, first_seen[header])
            cleaned[header] = normalized
            normalized_cells += normalized != original
        record = tuple(row.get(header, "") for header in headers)
        if record in seen:
            duplicates_removed += 1
            continue
        seen.add(record)
        output_rows.append(cleaned)

    missing = sum(not _clean_space(row.get(header, "")) for row in rows for header in headers)
    stream = io.StringIO(newline="")
    writer = csv.DictWriter(stream, fieldnames=headers, lineterminator="\r\n")
    writer.writeheader()
    writer.writerows(output_rows)
    report = {
        "rows_before": len(rows),
        "rows_after": len(output_rows),
        "missing_cells": missing,
        "duplicates_removed": duplicates_removed,
        "normalized_cells": normalized_cells,
    }
    return stream.getvalue(), report
