"""Flask entry point and JSON API for ClassPulse."""

from __future__ import annotations

from pathlib import Path

from flask import Flask, jsonify, render_template, request
from werkzeug.exceptions import RequestEntityTooLarge

from classpulse.analytics import analyze_survey, clean_survey, compare_answers, load_csv, parse_csv_text


ROOT = Path(__file__).resolve().parent.parent
DEFAULT_CSV = ROOT / "csv-parser" / "Class survey.csv"
MAX_UPLOAD_BYTES = 5 * 1024 * 1024


def create_app(csv_path: str | Path = DEFAULT_CSV) -> Flask:
    app = Flask(__name__)
    app.config["MAX_CONTENT_LENGTH"] = MAX_UPLOAD_BYTES
    app.config["SURVEY_PATH"] = Path(csv_path)

    @app.errorhandler(RequestEntityTooLarge)
    def too_large(_error):
        return jsonify({"error": "CSV uploads must be 5 MB or smaller."}), 413

    def active_survey():
        return load_csv(str(app.config["SURVEY_PATH"]))

    @app.get("/")
    def index():
        return render_template("index.html")

    @app.get("/api/analytics")
    def analytics():
        try:
            headers, rows = active_survey()
            return jsonify(analyze_survey(headers, rows))
        except (OSError, ValueError) as error:
            return jsonify({"error": str(error)}), 500

    @app.post("/api/analyze")
    def analyze_upload():
        uploaded = request.files.get("file")
        if not uploaded or not uploaded.filename:
            return jsonify({"error": "Choose a CSV file to upload."}), 400
        if not uploaded.filename.lower().endswith(".csv"):
            return jsonify({"error": "Upload a file with the .csv extension."}), 400
        try:
            text = uploaded.stream.read(MAX_UPLOAD_BYTES + 1).decode("utf-8-sig")
        except UnicodeDecodeError:
            return jsonify({"error": "The CSV must use UTF-8 text encoding."}), 400
        if len(text.encode("utf-8")) > MAX_UPLOAD_BYTES:
            return jsonify({"error": "CSV uploads must be 5 MB or smaller."}), 413
        try:
            headers, rows = parse_csv_text(text)
            return jsonify(analyze_survey(headers, rows))
        except ValueError as error:
            return jsonify({"error": str(error)}), 400

    @app.post("/api/clean")
    def download_cleaned():
        uploaded = request.files.get("file")
        if not uploaded or not uploaded.filename:
            return jsonify({"error": "Choose a CSV file to clean."}), 400
        if not uploaded.filename.lower().endswith(".csv"):
            return jsonify({"error": "Upload a file with the .csv extension."}), 400
        try:
            text = uploaded.stream.read(MAX_UPLOAD_BYTES + 1).decode("utf-8-sig")
        except UnicodeDecodeError:
            return jsonify({"error": "The CSV must use UTF-8 text encoding."}), 400
        if len(text.encode("utf-8")) > MAX_UPLOAD_BYTES:
            return jsonify({"error": "CSV uploads must be 5 MB or smaller."}), 413
        try:
            headers, rows = parse_csv_text(text)
            cleaned_csv, report = clean_survey(headers, rows)
        except ValueError as error:
            return jsonify({"error": str(error)}), 400
        response = app.response_class(
            cleaned_csv,
            mimetype="text/csv; charset=utf-8",
            headers={"Content-Disposition": 'attachment; filename="classpulse-cleaned.csv"'},
        )
        response.headers["X-Cleaned-Rows"] = str(report["rows_after"])
        response.headers["X-Duplicates-Removed"] = str(report["duplicates_removed"])
        response.headers["X-Normalized-Cells"] = str(report["normalized_cells"])
        response.headers["X-Missing-Cells"] = str(report["missing_cells"])
        return response

    @app.get("/api/clean-original")
    def download_cleaned_original():
        try:
            headers, rows = active_survey()
            cleaned_csv, report = clean_survey(headers, rows)
        except (OSError, ValueError) as error:
            return jsonify({"error": str(error)}), 500
        response = app.response_class(
            cleaned_csv,
            mimetype="text/csv; charset=utf-8",
            headers={"Content-Disposition": 'attachment; filename="classpulse-cleaned.csv"'},
        )
        response.headers["X-Cleaned-Rows"] = str(report["rows_after"])
        response.headers["X-Duplicates-Removed"] = str(report["duplicates_removed"])
        response.headers["X-Normalized-Cells"] = str(report["normalized_cells"])
        response.headers["X-Missing-Cells"] = str(report["missing_cells"])
        return response

    @app.route("/api/compare", methods=["GET", "POST"])
    def compare():
        first = request.args.get("first", "")
        second = request.args.get("second", "")
        if request.method == "POST":
            first = request.form.get("first", "")
            second = request.form.get("second", "")
            uploaded = request.files.get("file")
            if not uploaded or not uploaded.filename or not uploaded.filename.lower().endswith(".csv"):
                return jsonify({"error": "Choose a CSV file to compare."}), 400
            try:
                text = uploaded.stream.read(MAX_UPLOAD_BYTES + 1).decode("utf-8-sig")
            except UnicodeDecodeError:
                return jsonify({"error": "The CSV must use UTF-8 text encoding."}), 400
            if len(text.encode("utf-8")) > MAX_UPLOAD_BYTES:
                return jsonify({"error": "CSV uploads must be 5 MB or smaller."}), 413
            try:
                headers, rows = parse_csv_text(text)
                return jsonify(compare_answers(headers, rows, first, second))
            except ValueError as error:
                return jsonify({"error": str(error)}), 400
        try:
            headers, rows = active_survey()
            return jsonify(compare_answers(headers, rows, first, second))
        except (OSError, ValueError) as error:
            return jsonify({"error": str(error)}), 400

    return app


if __name__ == "__main__":
    create_app().run(host="127.0.0.1", port=5000, debug=False)
