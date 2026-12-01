# Exercise 3: show a random wholesome meme (page refreshes every 10 seconds)
import requests
from flask import Flask, render_template

app = Flask(__name__)
URL = "https://meme-api.com/gimme/wholesomememes"


@app.route("/")
def meme():
    try:
        response = requests.request("GET", URL, timeout=5)
        data = response.json()
        return render_template("meme.html", title=data["title"],
                               image=data["url"], subreddit=data["subreddit"])
    except (requests.RequestException, ValueError, KeyError):
        return render_template("meme.html", error="Could not load a meme. Trying again soon...")


if __name__ == "__main__":
    app.run(debug=True)
