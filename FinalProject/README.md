# Job Skills Analyzer (ITM352 Capstone)

This app shows an MIS student which skills employers ask for in job postings and which ones the student is still missing. It collects postings, counts the skills with Pandas, compares them to the student's own skills, and shows a "skill gap" report with charts.

## How to run

```bash
pip install -r requirements.txt
python app.py
```

Then open http://127.0.0.1:5000 in your browser.



## How to use

1. **Choose job postings.** Pick one of three sources:
   - the sample Hawaii MIS postings;
   - a list of job ad URLs, one per line, for the app to scrape;
   - your own CSV file with `title` and `description` columns.
2. **Enter your skills,** separated by commas, for example `Excel, Python`.
4. Click **Analyze**. The results page shows:
   - your missing skills, ranked by demand;
   - a bar chart of the top skills and a have/missing pie chart;
   - a table of all the top skills.
5. Click **Download results** to save the analyzed postings as a CSV file.

## Files

| File | What it does |
| --- | --- |
| `app.py` | Flask web app: routes, forms, error pages |
| `skills.py` | Core logic: scraping, file I/O, skill extraction, Pandas analysis, charts |
| `templates/` | HTML pages (home form and results) |
| `data/sample_postings.csv` | 12 made-up sample postings for demos and testing |
| `test_skills.py` | 17 automated tests |

## How each course topic is used

| Requirement | Where |
| --- | --- |
| Inputs/outputs | HTML forms, URL list, CSV upload → results page, charts, CSV download |
| Functions | Each step is its own function in `skills.py` |
| Data types | Lists, sets, dictionaries (`SKILL_PATTERNS`), Pandas DataFrames |
| Error handling | Bad URLs, failed requests, wrong file type, missing columns, empty input, file too large, AI failure → keyword fallback |
| Web scraping | `scrape_postings()` uses requests + BeautifulSoup |
| File I/O | `load_postings()`, `save_postings()`, chart PNG files |
| Data analysis / Pandas | `count_skills()`, `skill_gap()` |
| Statistical charts | `make_charts()` uses Matplotlib |
| Web application | Flask (`app.py`) |
| Stretch goal | `extract_skills_ai()` calls an LLM API, then checks its JSON reply |

## Test plan and results

Run the tests with `python -m pytest -v`. All 17 tests pass. The scraping tests use a fake web page, so they work without internet.

| # | Test | Input | Expected result | Result |
| --- | --- | --- | --- | --- |
| 1 | Find keywords | "Need SQL, Excel and Power BI." | SQL, Excel, Power BI | Pass |
| 2 | Whole words only | "JavaScript and reporting" | Finds JavaScript, but not Java or R | Pass |
| 3 | No skills | "Must love dogs." | Empty set | Pass |
| 4 | AI with no key | use_ai on, no key | Falls back to keywords | Pass |
| 5 | AI error | AI raises an error | Falls back to keywords | Pass |
| 6 | Count skills | 2 postings with SQL | SQL = 2 postings, 100% | Pass |
| 7 | Skill gap | User has "sql" | SQL in "have"; Excel and Python "missing" | Pass |
| 8 | Parse skill list | "sql, excel\npython;; " | SQL, Excel, Python | Pass |
| 9 | Missing file | "nope.csv" | FileNotFoundError | Pass |
| 10 | Wrong CSV columns | CSV without description | ValueError | Pass |
| 11 | Bad URL | "not a url" | Skipped with message | Pass |
| 12 | Parse HTML | Fake job page | Gets title; removes script | Pass |
| 13 | Home page | GET / | Page loads | Pass |
| 14 | Analyze sample | Sample data + "Excel" | Results page with skill gap | Pass |
| 15 | Wrong upload type | notes.txt | Error message, status 400 | Pass |
| 16 | No URLs | Blank URL box | Error message, status 400 | Pass |
| 17 | Download | After an analysis | CSV file downloads | Pass |

Manual test to do before the demo: paste 3–5 real job ad URLs and confirm the results look right.

## Use of AI

*I used a moderate amount of AI in this project, mainly Claude and GitHub Copilot, as a helper rather than a replacement for my own work. I used Claude early on to turn my proposal into a first working prototype. When I saw how quickly it could do that, I added features that needed my own judgment: a dataset of real Hawaii job postings that I collected and cleaned myself, and a mapping of missing skills to UH ITM courses. I used Copilot inside VS Code for autocomplete while writing functions, mostly for repetitive code such as Pandas grouping, Matplotlib chart settings and Flask routes. I checked each suggestion against what I learned in ITM352 before accepting it. AI also helped with harder parts like the BeautifulSoup scraping code and the regex skill patterns. I tested these myself and fixed problems the AI missed. For example, the first keyword list counted "R" inside other words and "Java" inside "JavaScript," so I changed the patterns to match whole words only and wrote a test for that case. For the AI skill extractor, I made sure the program checks the AI's reply before using it and falls back to keyword matching if the reply is bad. I also used AI to suggest test cases and to help draft my documentation and video scripts, and I reviewed and edited everything.*

