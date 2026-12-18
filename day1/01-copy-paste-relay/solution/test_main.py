import pytest

from config import SLEEP_COLUMN
from main import average_sleep


def make_row(hours):
    return {SLEEP_COLUMN: hours}


@pytest.mark.parametrize(
    ("cleaned_rows", "expected"),
    [
        ([make_row(6.0), make_row(8.0)], 7.0),
        ([make_row(7.5)], 7.5),
        ([make_row(0.0), make_row(24.0)], 12.0),
        ([make_row(6.5), make_row(7.0)], 6.75),
    ],
)
def test_average_sleep_returns_mean_of_cleaned_rows(cleaned_rows, expected):
    all_rows = [make_row(100.0)]

    assert average_sleep(all_rows, cleaned_rows) == expected


def test_average_sleep_with_no_cleaned_rows_raises_zero_division_error():
    with pytest.raises(ZeroDivisionError):
        average_sleep([], [])


def test_average_sleep_with_missing_sleep_value_raises_key_error():
    with pytest.raises(KeyError):
        average_sleep([], [{}])


def test_average_sleep_with_non_numeric_sleep_value_raises_type_error():
    with pytest.raises(TypeError):
        average_sleep([], [make_row("six")])
