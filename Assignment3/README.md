# Hawaii Trivia Quiz (Web Version)

My Assignment 1 console quiz turned into a Flask web app.

## Setup and Use
1. `pip install flask`
2. `python app.py`, then open http://127.0.0.1:5000
3. Enter your name, pick Easy / Medium / Hard, and answer the questions.
4. Run tests: `python -m unittest test_app.py`

## Files
| File | Purpose |
|---|---|
| `app.py` | Flask server: pages + REST API |
| `questions.json` | All questions, answers and difficulty levels |
| `scores.json` | Score history (created automatically) |
| `templates/index.html` | Name form, difficulty choice, score history |
| `templates/quiz.html` | Quiz page |
| `static/quiz.js` | Shows questions and instant feedback |
| `static/style.css` | Page styling |
| `test_app.py` | 10 automated tests |

## Design Choices
- Each question in `questions.json` has `id`, `difficulty`, `text`, `answer` and a `wrong` list. Like Assignment 1, the number of options can vary (4–6).
- Answers are never sent to the browser. The server checks each answer, so users can't cheat by viewing the page source.
- The current quiz (score, missed questions, start time) is stored in the Flask session.

## How the Requirements Are Met
| # | Requirement | How it is met |
|---|---|---|
| 1 | User interface | Clean card layout (`style.css`). Option buttons turn green/red when clicked (`quiz.js`). |
| 2 | Question display | Questions load from `questions.json` through `/api/questions`. Question order and options are shuffled every quiz. |
| 3 | Answer feedback | `/api/answer` returns right/wrong right away, and the score updates on screen. |
| 4 | Data management | Questions in `questions.json`, scores in `scores.json`, both read and written by Python in `app.py`. |
| 5 | Backend | Flask. REST API: `GET /api/questions`, `POST /api/answer`, `GET` and `POST /api/scores`. |
| 6 | Final score and feedback | Results show correct, incorrect, points, time taken, and missed questions with answers ("Areas for improvement"). |
| 7 | Errors and validation | Name must be 1–20 letters. Bad difficulty, a missing question file, or answering twice all show friendly messages. |
| 8 | User-friendliness | One question at a time, clear buttons, "Back to home" link, works on phones (viewport tag). |
| 9 | Documentation | This README plus comments in every file. |
| 10 | Performance | Small JSON files. Only one question is shown at a time with no page reloads. |
| 11 | Quality assurance | `test_app.py` has 10 tests covering every route, validation, scoring and history. I also played full quizzes in the browser. |
| 12 | Maintainability | Small single-job functions, clear names, and questions kept separate from code. |
| IR1 | Persistent user + history | The name is saved in a permanent session cookie (30 days). Return visitors see "Welcome back" and their score history. "Not you?" clears it. |
| IR2 | Difficulty levels | Every question has a difficulty. Users pick a level and only get those questions. Scoring: Easy 1 pt, Medium 2 pts, Hard 3 pts per correct answer. |

## Use of AI
I used Claude (Anthropic) to draft the Flask routes, `quiz.js`, the tests and this README. I chose the features and the Hawaii questions. I also kept the code simple so I understand every part. Then I reviewed and tested everything. Each file notes where AI was used.
