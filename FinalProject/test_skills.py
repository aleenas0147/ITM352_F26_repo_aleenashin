"""
test_skills.py - Automated tests. Run with:  python -m pytest -v
"""

import io

import pandas as pd
import pytest

import skills
from app import app


# ---------- skill extraction ----------

def test_keywords_found():
    found = skills.extract_skills_keywords("Need SQL, Excel and Power BI.")
    assert found == {"SQL", "Excel", "Power BI"}


def test_whole_words_only():
    # "R" should not match inside other words, "Java" not inside "JavaScript"
    found = skills.extract_skills_keywords("Requires JavaScript and reporting")
    assert "R" not in found and "Java" not in found and "JavaScript" in found


def test_no_skills():
    assert skills.extract_skills_keywords("Must love dogs.") == set()


def test_ai_falls_back_without_key(monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    found, method = skills.extract_skills("Python job", use_ai=True)
    assert method == "keywords" and found == {"Python"}


def test_ai_falls_back_on_error(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "fake")
    def broken(*a, **k):
        raise ValueError("bad reply")
    monkeypatch.setattr(skills, "extract_skills_ai", broken)
    found, method = skills.extract_skills("SQL job", use_ai=True)
    assert method == "keywords" and found == {"SQL"}


# ---------- analysis ----------

def make_df():
    return pd.DataFrame({"title": ["A", "B"],
                         "description": ["SQL and Excel", "SQL and Python"]})


def test_count_skills():
    _, counts, _ = skills.count_skills(make_df())
    sql = counts[counts.skill == "SQL"].iloc[0]
    assert sql.postings == 2 and sql.percent == 100.0


def test_skill_gap():
    _, counts, _ = skills.count_skills(make_df())
    have, missing = skills.skill_gap(counts, ["sql"])  # lower case still matches
    assert list(have.skill) == ["SQL"]
    assert set(missing.skill) == {"Excel", "Python"}


def test_parse_skill_list():
    assert skills.parse_skill_list("sql, excel\npython;; ") == ["SQL", "Excel", "Python"]


# ---------- file I/O ----------

def test_load_missing_file():
    with pytest.raises(FileNotFoundError):
        skills.load_postings("nope.csv")


def test_load_bad_columns(tmp_path):
    p = tmp_path / "bad.csv"
    p.write_text("name,text\nx,y\n")
    with pytest.raises(ValueError):
        skills.load_postings(str(p))


# ---------- scraping (no internet needed) ----------

def test_scrape_rejects_bad_url():
    df, errors = skills.scrape_postings(["not a url"])
    assert df.empty and "Skipped" in errors[0]


def test_scrape_parses_html(monkeypatch):
    class FakeResp:
        text = ("<html><title>Data Analyst</title><body><script>x</script>"
                "<p>We need SQL and Tableau skills for this analyst job in Honolulu.</p></body></html>")
        def raise_for_status(self):
            pass
    monkeypatch.setattr(skills.requests, "get", lambda *a, **k: FakeResp())
    df, errors = skills.scrape_postings(["https://example.com/job"])
    assert errors == [] and df.iloc[0]["title"] == "Data Analyst"
    assert "x" not in df.iloc[0]["description"].split()  # script removed


# ---------- web app ----------

@pytest.fixture
def client():
    app.config["TESTING"] = True
    return app.test_client()


def test_home_page(client):
    assert b"Job Skills Analyzer" in client.get("/").data


def test_analyze_sample(client):
    r = client.post("/analyze", data={"source": "sample", "my_skills": "Excel"})
    assert r.status_code == 200 and b"skill gap" in r.data


def test_upload_wrong_type(client):
    r = client.post("/analyze", data={"source": "upload",
                                      "csv_file": (io.BytesIO(b"x"), "notes.txt")},
                    content_type="multipart/form-data")
    assert r.status_code == 400 and b".csv" in r.data


def test_no_urls(client):
    r = client.post("/analyze", data={"source": "urls", "urls": "  "})
    assert r.status_code == 400


def test_download_after_analyze(client):
    client.post("/analyze", data={"source": "sample"})
    r = client.get("/download")
    assert r.status_code == 200 and b"skills" in r.data
