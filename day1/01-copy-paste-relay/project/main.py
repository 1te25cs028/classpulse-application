from config import SLEEP_COLUMN
from utils import load_rows, clean_rows


def average_sleep(all_rows, cleaned_rows):
    total = sum(row[SLEEP_COLUMN] for row in cleaned_rows)
    return total / len(cleaned_rows)


def main():
    all_rows = load_rows()
    cleaned = clean_rows(all_rows)

    print(f"Rows loaded: {len(all_rows)}")
    print(f"Valid rows:  {len(cleaned)}")
    print(f"Average sleep: {average_sleep(all_rows, cleaned):.1f} hours")


if __name__ == "__main__":
    main()
