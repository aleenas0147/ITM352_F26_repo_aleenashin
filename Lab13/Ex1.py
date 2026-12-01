# Exercise 1: first Flask app with one route
from flask import Flask

app = Flask(__name__)


@app.route("/")
def home():
    return "Welcome to Aleena's web site!"


if __name__ == "__main__":
    app.run(debug=True)   # debug mode, runs at http://127.0.0.1:5000
