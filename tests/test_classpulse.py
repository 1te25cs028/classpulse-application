import csv
import io
import unittest
from pathlib import Path

from classpulse.analytics import analyze_survey, clean_survey, compare_answers, load_csv, parse_csv_text
from classpulse.app import create_app


ROOT = Path(__file__).resolve().parents[1]
SURVEY_PATH = ROOT / "csv-parser" / "Class survey.csv"
BEVERAGE = "Tea, coffee or neither"
PROGRAMMING = "Favourite programming language"
IPL = "Favourite IPL team"
SINGER = "Favourite singer"


class SurveyAnalyticsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.headers, cls.rows = load_csv(str(SURVEY_PATH))
        cls.report = analyze_survey(cls.headers, cls.rows)

    def test_real_survey_counts_and_beverage_tie_use_submitted_data(self):
        self.assertEqual(len(self.rows), 103)
        self.assertEqual(self.report["stats"]["question_count"], 15)
        beverage = next(question for question in self.report["questions"] if question["key"] == BEVERAGE)
        self.assertEqual(beverage["total_answers"], 103)
        self.assertEqual(
            {answer["label"]: answer["count"] for answer in beverage["answers"]},
            {"Coffee": 35, "Neither": 35, "Tea": 33},
        )
        self.assertTrue(any("tied for the beverage lead" in insight for insight in self.report["insights"]))

    def test_profiles_only_include_anonymous_preference_fields(self):
        self.assertEqual(len(self.report["profiles"]), 103)
        self.assertEqual(set(self.report["profiles"][0]["favorites"]), {BEVERAGE, PROGRAMMING, IPL, SINGER})
        self.assertNotIn("Timestamp", self.report["profiles"][0])
        self.assertNotIn("Section", self.report["profiles"][0])

    def test_compare_counts_only_rows_with_both_answers(self):
        result = compare_answers(
            ["Drink", "Language"],
            [{"Drink": "Tea", "Language": "Python"}, {"Drink": "Tea", "Language": ""}],
            "Drink",
            "Language",
        )
        self.assertEqual(result["total_responses"], 1)
        self.assertEqual(result["pairs"], [{"first": "Tea", "second": "Python", "count": 1}])
        with self.assertRaises(ValueError):
            compare_answers(["Drink", "Language"], [], "Drink", "Drink")

    def test_cleaning_preserves_blanks_normalizes_known_aliases_and_removes_exact_duplicates(self):
        headers, rows = parse_csv_text(
            '"Tea, coffee or neither","Favourite IPL team","Favourite singer"\n'
            " chai ,rcb, ARIJIT Singh \n"
            " chai ,rcb, ARIJIT Singh \n"
            "tea,RCB,Arijit Singh\n"
            ",CSK,\n"
        )
        content, report = clean_survey(headers, rows)
        cleaned_rows = list(csv.DictReader(io.StringIO(content)))
        self.assertEqual(report["rows_before"], 4)
        self.assertEqual(report["rows_after"], 3)
        self.assertEqual(report["duplicates_removed"], 1)
        self.assertEqual(report["missing_cells"], 2)
        self.assertEqual(cleaned_rows[0]["Tea, coffee or neither"], "Tea")
        self.assertEqual(cleaned_rows[0]["Favourite IPL team"], "RCB")
        self.assertEqual(cleaned_rows[-1]["Tea, coffee or neither"], "")

    def test_csv_validation_rejects_empty_headers_and_extra_cells(self):
        for invalid in (
            "",
            "Drink,drink\nTea,Coffee\n",
            "Drink\nTea,coffee\n",
            "Drink,Language\nTea\n",
        ):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                parse_csv_text(invalid)

    def test_numeric_summary_ignores_non_finite_values(self):
        report = analyze_survey(
            ["Hours of sleep"],
            [{"Hours of sleep": "nan"}, {"Hours of sleep": "inf"}, {"Hours of sleep": "7"}],
        )
        self.assertEqual(
            report["stats"]["summary"],
            [{"label": "Hours of sleep", "average": 7.0, "count": 1}],
        )


class ClassPulseRouteTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = create_app(SURVEY_PATH)
        cls.app.config["TESTING"] = True
        cls.client = cls.app.test_client()

    def test_dashboard_and_analytics_endpoint_load_real_data(self):
        page = self.client.get("/")
        self.assertEqual(page.status_code, 200)
        response = self.client.get("/api/analytics")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()["stats"]["total_responses"], 103)

    def test_upload_validation_and_analysis(self):
        missing = self.client.post("/api/analyze")
        self.assertEqual(missing.status_code, 400)
        invalid = self.client.post(
            "/api/analyze",
            data={"file": (io.BytesIO(b"not csv"), "survey.txt")},
            content_type="multipart/form-data",
        )
        self.assertEqual(invalid.status_code, 400)
        uploaded = self.client.post(
            "/api/analyze",
            data={"file": (io.BytesIO(b"Drink,Language\nTea,Python\n"), "survey.csv")},
            content_type="multipart/form-data",
        )
        self.assertEqual(uploaded.status_code, 200)
        self.assertEqual(uploaded.get_json()["stats"]["total_responses"], 1)

    def test_clean_download_returns_a_separate_csv_copy(self):
        response = self.client.get("/api/clean-original")
        self.assertEqual(response.status_code, 200)
        self.assertIn("attachment", response.headers["Content-Disposition"])
        self.assertEqual(response.headers["X-Cleaned-Rows"], "103")
        self.assertTrue(response.get_data(as_text=True).startswith("Timestamp,"))

    def test_comparison_route_rejects_same_question(self):
        response = self.client.get("/api/compare?first=Section&second=Section")
        self.assertEqual(response.status_code, 400)


if __name__ == "__main__":
    unittest.main()
