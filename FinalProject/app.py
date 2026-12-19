"""
app.py - Flask web app for the Job Skills Analyzer.

Run:  python app.py   then open http://127.0.0.1:5000
"""

import os

from flask import Flask, render_template, request, send_file

import skills

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 2 * 1024 * 1024  # uploads up to 2 MB

SAMPLE_CSV = os.path.join(skills.DATA_DIR, "sample_postings.csv")
LAST_SCRAPE = os.path.join(skills.DATA_DIR, "scraped_postings.csv")
RESULTS_CSV = os.path.join(skills.DATA_DIR, "results.csv")


def get_postings(form, files):
    """Pick the data source the user chose. Returns (DataFrame, messages)."""
    source = form.get("source", "sample")
    messages = []

    if source == "urls":
        urls = form.get("urls", "").splitlines()
        if not any(u.strip() for u in urls):
            raise ValueError("Please paste at least one job posting URL.")
        df, messages = skills.scrape_postings(urls)
        if df.empty:
            raise ValueError("None of the URLs could be scraped. " + " ".join(messages))
        skills.save_postings(df, LAST_SCRAPE)

    elif source == "upload":
        f = files.get("csv_file")
        if not f or not f.filename:
            raise ValueError("Please choose a CSV file to upload.")
        if not f.filename.lower().endswith(".csv"):
            raise ValueError("The file must be a .csv file.")
        path = os.path.join(skills.DATA_DIR, "uploaded.csv")
        f.save(path)
        df = skills.load_postings(path)

    else:
        df = skills.load_postings(SAMPLE_CSV)

    return df, messages


@app.route("/")
def index():
    ai_ready = bool(os.environ.get("OPENAI_API_KEY"))
    return render_template("index.html", ai_ready=ai_ready)


@app.route("/analyze", methods=["POST"])
def analyze():
    my_skills = skills.parse_skill_list(request.form.get("my_skills", ""))
    use_ai = request.form.get("use_ai") == "on"
    try:
        df, messages = get_postings(request.form, request.files)
        df, counts, method = skills.count_skills(df, use_ai)
    except (ValueError, FileNotFoundError) as e:
        return render_template("index.html", error=str(e),
                               ai_ready=bool(os.environ.get("OPENAI_API_KEY"))), 400

    have, missing = skills.skill_gap(counts, my_skills)
    charts = skills.make_charts(counts, have, missing)
    skills.save_postings(df, RESULTS_CSV)

    if use_ai and method == "keywords":
        messages.append("AI was not available, so keyword matching was used instead.")

    return render_template(
        "results.html",
        n_postings=len(df), method=method, messages=messages,
        my_skills=my_skills, charts=charts,
        top=counts.head(15).to_dict("records"),
        missing=missing.head(10).to_dict("records"),
        have=have.to_dict("records"),
    )


@app.route("/download")
def download():
    if not os.path.exists(RESULTS_CSV):
        return "No results yet. Run an analysis first.", 404
    return send_file(RESULTS_CSV, as_attachment=True, download_name="job_skills_results.csv")


@app.errorhandler(413)
def too_large(e):
    return render_template("index.html", error="File is too large (2 MB max)."), 413


if __name__ == "__main__":
    app.run(debug=True)
