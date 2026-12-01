# Hawaii Trivia Quiz - Flask web version of my Assignment 1 console quiz.
# AI use: Claude (Anthropic) drafted the first version of these routes with the
# prompt "convert my console quiz to a simple Flask app with a JSON question
# file, sessions and difficulty levels". I reviewed, simplified and tested it.

import json
import random
import time
from datetime import timedelta
from pathlib import Path

from flask import Flask, jsonify, redirect, render_template, request, session, url_for

BASE_DIR = Path(__file__).resolve().parent
QUESTION_FILE = BASE_DIR / "questions.json"   # all questions live here
SCORE_FILE = BASE_DIR / "scores.json"         # score history, created automatically
POINTS = {"easy": 1, "medium": 2, "hard": 3}  # points per correct answer by level

app = Flask(__name__)
app.secret_key = "itm352-hawaii-quiz"                 # signs the session cookie
app.permanent_session_lifetime = timedelta(days=30)  # remember the user for 30 days


# ---------- data helpers ----------

def load_questions():
    """Read every question from the JSON file."""
    with open(QUESTION_FILE, encoding="utf-8") as file:
        return json.load(file)


def load_scores():
    """Return {name: [score records]}; empty if no scores saved yet."""
    if not SCORE_FILE.exists():
        return {}
    with open(SCORE_FILE, encoding="utf-8") as file:
        return json.load(file)


def save_scores(scores):
    with open(SCORE_FILE, "w", encoding="utf-8") as file:
        json.dump(scores, file, indent=2)


def is_valid_name(name):
    """Names must be 1-20 characters: letters and spaces only."""
    return 0 < len(name) <= 20 and name.replace(" ", "").isalpha()


# ---------- pages ----------

@app.route("/", methods=["GET", "POST"])
def index():
    """First visit: ask for a name. Return visit: welcome back + history."""
    error = None
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        if is_valid_name(name):
            session.permanent = True      # keep the cookie after the browser closes
            session["name"] = name
            return redirect(url_for("index"))
        error = "Please enter a name of 1-20 letters (spaces allowed)."

    name = session.get("name")
    history = load_scores().get(name, []) if name else []
    return render_template("index.html", name=name, history=history, error=error)


@app.route("/logout")
def logout():
    """'Not you?' link - forget the saved name."""
    session.clear()
    return redirect(url_for("index"))


@app.route("/quiz")
def quiz():
    if "name" not in session:
        return redirect(url_for("index"))
    difficulty = request.args.get("difficulty")
    if difficulty not in POINTS:
        return redirect(url_for("index"))
    return render_template("quiz.html", difficulty=difficulty)


# ---------- REST API ----------

@app.route("/api/questions")
def api_questions():
    """Return shuffled questions for one difficulty (answers are NOT sent)."""
    difficulty = request.args.get("difficulty")
    if difficulty not in POINTS:
        return jsonify(error="Please choose easy, medium or hard."), 400
    try:
        questions = load_questions()
    except (OSError, json.JSONDecodeError):
        return jsonify(error="Sorry, the questions could not be loaded."), 500

    chosen = [q for q in questions if q["difficulty"] == difficulty]
    random.shuffle(chosen)                     # random question order

    # Remember this quiz in the session so the server can check answers
    session["quiz"] = {"difficulty": difficulty, "ids": [q["id"] for q in chosen],
                       "answered": [], "correct": 0, "missed": [], "start": time.time()}

    result = []
    for q in chosen:
        options = [q["answer"]] + q["wrong"]
        random.shuffle(options)                # random answer order
        result.append({"id": q["id"], "text": q["text"], "options": options})
    return jsonify(result)


@app.route("/api/answer", methods=["POST"])
def api_answer():
    """Check one answer and update the score kept in the session."""
    quiz = session.get("quiz")
    data = request.get_json(silent=True) or {}
    qid = data.get("id")
    if not quiz or qid not in quiz["ids"] or qid in quiz["answered"]:
        return jsonify(error="That question is not part of your current quiz."), 400

    question = next(q for q in load_questions() if q["id"] == qid)
    correct = data.get("choice") == question["answer"]
    quiz["answered"].append(qid)
    if correct:
        quiz["correct"] += 1
    else:
        quiz["missed"].append({"text": question["text"], "answer": question["answer"]})
    session["quiz"] = quiz                     # save the changes to the session
    return jsonify(correct=correct, answer=question["answer"], correct_count=quiz["correct"])


@app.route("/api/scores", methods=["GET", "POST"])
def api_scores():
    """GET: this user's history. POST: save the finished quiz and return results."""
    name = session.get("name")
    if not name:
        return jsonify(error="Please enter your name first."), 401
    scores = load_scores()
    if request.method == "GET":
        return jsonify(scores.get(name, []))

    quiz = session.pop("quiz", None)
    if not quiz:
        return jsonify(error="No quiz in progress."), 400
    total = len(quiz["ids"])
    record = {
        "difficulty": quiz["difficulty"],
        "correct": quiz["correct"],
        "total": total,
        "points": quiz["correct"] * POINTS[quiz["difficulty"]],
        "max_points": total * POINTS[quiz["difficulty"]],
        "seconds": round(time.time() - quiz["start"]),
        "date": time.strftime("%Y-%m-%d %H:%M"),
    }
    scores.setdefault(name, []).append(record)
    save_scores(scores)
    return jsonify(record | {"incorrect": total - quiz["correct"], "missed": quiz["missed"]}), 201


if __name__ == "__main__":
    app.run(debug=True)