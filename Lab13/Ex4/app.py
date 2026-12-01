# Exercise 4: skeleton of my Hawaii Trivia Quiz (mock-up pages, no real logic yet)
# Made with approach iii: I gave Claude my Assignment 1 quiz.py and asked it to
# "create a Flask application for this quiz game", then cut it down to a skeleton.
from flask import Flask, render_template, request

app = Flask(__name__)

# One sample question just to show the layout (real questions will come from a file)
SAMPLE = {"text": "What is the capital city of Hawaii?",
          "options": ["Honolulu", "Hilo", "Kailua", "Lahaina"]}


@app.route("/")
def index():
    return render_template("index.html")          # name + start quiz


@app.route("/quiz", methods=["GET", "POST"])
def quiz():
    name = request.form.get("name", "Player")
    return render_template("quiz.html", name=name, question=SAMPLE)


@app.route("/results", methods=["POST"])
def results():
    return render_template("results.html", score=1, total=1)   # TODO: real scoring


@app.route("/history")
def history():
    return render_template("history.html")        # TODO: load scores from a file


if __name__ == "__main__":
    app.run(debug=True)
