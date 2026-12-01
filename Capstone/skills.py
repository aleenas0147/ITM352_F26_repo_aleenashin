"""
skills.py - Core logic for the Job Skills Analyzer.

Every step of the program is its own small function:
  scrape_postings()  -> web scraping (requests + BeautifulSoup)
  load/save CSV      -> file I/O
  extract_skills()   -> keyword matching, or AI (stretch goal)
  count_skills()     -> Pandas data analysis
  skill_gap()        -> compare demand to the user's own skills
  make_charts()      -> Matplotlib statistical charts
"""

import json
import os
import re

import matplotlib
matplotlib.use("Agg")  # draw charts without a screen (needed inside Flask)
import matplotlib.pyplot as plt
import pandas as pd
import requests
from bs4 import BeautifulSoup

# Skills we look for when AI is not available. Key = display name,
# value = regex pattern (\b means "whole word" so "R" does not match "React").
SKILL_PATTERNS = {
    "Python": r"\bpython\b",
    "SQL": r"\bsql\b",
    "Excel": r"\bexcel\b",
    "Tableau": r"\btableau\b",
    "Power BI": r"\bpower\s?bi\b",
    "Java": r"\bjava\b",
    "JavaScript": r"\bjavascript\b",
    "HTML/CSS": r"\bhtml\b|\bcss\b",
    "R": r"\br\b(?!&)",
    "Salesforce": r"\bsalesforce\b",
    "SAP": r"\bsap\b",
    "AWS": r"\baws\b|amazon web services",
    "Azure": r"\bazure\b",
    "Networking": r"\bnetwork(ing)?\b",
    "Cybersecurity": r"\bcyber\s?security\b|\bsecurity\b",
    "Project Management": r"project management|\bpmp\b",
    "Agile/Scrum": r"\bagile\b|\bscrum\b",
    "Data Analysis": r"data analy(sis|tics)",
    "Communication": r"\bcommunication\b",
    "Help Desk": r"help ?desk|technical support",
}

DATA_DIR = os.path.join(os.path.dirname(__file__), "data")
CHART_DIR = os.path.join(os.path.dirname(__file__), "static", "charts")


# ---------- File I/O ----------

def load_postings(path):
    """Read job postings from a CSV file. Needs 'title' and 'description' columns."""
    if not os.path.exists(path):
        raise FileNotFoundError(f"File not found: {path}")
    df = pd.read_csv(path)
    for col in ("title", "description"):
        if col not in df.columns:
            raise ValueError(f"CSV is missing the '{col}' column")
    df = df.dropna(subset=["description"])
    if df.empty:
        raise ValueError("The CSV has no job descriptions")
    return df


def save_postings(df, path):
    """Save postings to CSV so we do not have to scrape again."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    df.to_csv(path, index=False)


# ---------- Web scraping ----------

def scrape_postings(urls, timeout=10):
    """Download each job ad URL and keep its title and visible text.

    Returns (DataFrame of postings, list of error messages).
    One bad URL does not stop the others.
    """
    rows, errors = [], []
    headers = {"User-Agent": "ITM352-student-project"}
    for url in urls:
        url = url.strip()
        if not url:
            continue
        if not url.startswith(("http://", "https://")):
            errors.append(f"Skipped (not a web address): {url}")
            continue
        try:
            resp = requests.get(url, headers=headers, timeout=timeout)
            resp.raise_for_status()
        except requests.RequestException as e:
            errors.append(f"Could not load {url}: {e}")
            continue
        soup = BeautifulSoup(resp.text, "html.parser")
        for tag in soup(["script", "style", "nav", "footer"]):
            tag.decompose()  # remove parts that are not the job ad
        title = soup.title.get_text(strip=True) if soup.title else url
        text = " ".join(soup.get_text(" ").split())
        if len(text) < 50:
            errors.append(f"Page had almost no text: {url}")
            continue
        rows.append({"title": title, "company": "", "location": "",
                     "description": text, "url": url})
    return pd.DataFrame(rows), errors


# ---------- Skill extraction ----------

def extract_skills_keywords(text):
    """Return the set of known skills found in text using regex."""
    text = text.lower()
    return {name for name, pattern in SKILL_PATTERNS.items()
            if re.search(pattern, text)}


def extract_skills_ai(text, api_key, model="gpt-4o-mini"):
    """STRETCH GOAL: ask an LLM to list the skills in a job description.

    We ask for JSON only, then check the reply with Python before trusting it.
    Raises an exception on any problem so the caller can fall back.
    """
    prompt = ("List the technical and business skills required in this job "
              "posting. Reply with ONLY a JSON list of short skill names, "
              'like ["SQL", "Excel"].\n\n' + text[:4000])
    resp = requests.post(
        "https://api.openai.com/v1/chat/completions",
        headers={"Authorization": f"Bearer {api_key}"},
        json={"model": model, "temperature": 0,
              "messages": [{"role": "user", "content": prompt}]},
        timeout=30,
    )
    resp.raise_for_status()
    reply = resp.json()["choices"][0]["message"]["content"].strip()
    reply = reply.strip("`").removeprefix("json").strip()  # remove ```json fences
    skills = json.loads(reply)
    if not isinstance(skills, list):
        raise ValueError("AI did not return a list")
    # Clean up: keep short strings only, Title Case so "sql" and "SQL" match
    return {normalize_skill(s) for s in skills if isinstance(s, str) and 0 < len(s) < 40}


def normalize_skill(name):
    """Map a skill name to our standard spelling when we know it."""
    for known in SKILL_PATTERNS:
        if name.strip().lower() == known.lower():
            return known
    found = extract_skills_keywords(name)
    return found.pop() if len(found) == 1 else name.strip().title()


def extract_skills(text, use_ai=False):
    """Use AI if asked and a key is set; otherwise (or on error) use keywords.

    Returns (skills set, method used).
    """
    api_key = os.environ.get("OPENAI_API_KEY")
    if use_ai and api_key:
        try:
            return extract_skills_ai(text, api_key), "AI"
        except Exception:
            pass  # fall back so the program still works
    return extract_skills_keywords(text), "keywords"


# ---------- Data analysis ----------

def count_skills(df, use_ai=False):
    """Add a 'skills' column and return a table of skill counts.

    Result columns: skill, postings, percent (share of postings that ask for it).
    """
    results = [extract_skills(desc, use_ai) for desc in df["description"]]
    df = df.copy()
    df["skills"] = [", ".join(sorted(s)) for s, _ in results]
    methods = {m for _, m in results}

    all_skills = [skill for s, _ in results for skill in s]
    if not all_skills:
        counts = pd.DataFrame(columns=["skill", "postings", "percent"])
    else:
        counts = (pd.Series(all_skills).value_counts()
                  .rename_axis("skill").reset_index(name="postings"))
        counts["percent"] = (counts["postings"] / len(df) * 100).round(1)
    return df, counts, ", ".join(sorted(methods))


def skill_gap(counts, my_skills):
    """Split in-demand skills into ones the user has and ones they are missing."""
    mine = {s.lower() for s in my_skills}
    have = counts[counts["skill"].str.lower().isin(mine)]
    missing = counts[~counts["skill"].str.lower().isin(mine)]
    return have, missing


def parse_skill_list(text):
    """Turn 'SQL, excel\\npython' into ['SQL', 'Excel', 'Python']."""
    parts = re.split(r"[,\n;]+", text or "")
    return [normalize_skill(p) for p in parts if p.strip()]


# ---------- Charts ----------

def make_charts(counts, have, missing, top_n=10):
    """Save two PNG charts and return their file names."""
    os.makedirs(CHART_DIR, exist_ok=True)
    files = []

    top = counts.head(top_n).iloc[::-1]  # reverse so biggest is on top
    if not top.empty:
        have_set = set(have["skill"])
        colors = ["#2a9d8f" if s in have_set else "#e76f51" for s in top["skill"]]
        fig, ax = plt.subplots(figsize=(7, 4.5))
        ax.barh(top["skill"], top["percent"], color=colors)
        ax.set_xlabel("% of postings that ask for this skill")
        ax.set_title(f"Top {len(top)} skills (green = you have it, orange = missing)")
        fig.tight_layout()
        fig.savefig(os.path.join(CHART_DIR, "top_skills.png"))
        plt.close(fig)
        files.append("top_skills.png")

    if len(have) + len(missing) > 0:
        fig, ax = plt.subplots(figsize=(4.5, 4.5))
        ax.pie([len(have), len(missing)], labels=["Have", "Missing"],
               colors=["#2a9d8f", "#e76f51"], autopct="%1.0f%%", startangle=90)
        ax.set_title("Your coverage of in-demand skills")
        fig.tight_layout()
        fig.savefig(os.path.join(CHART_DIR, "gap.png"))
        plt.close(fig)
        files.append("gap.png")
    return files
