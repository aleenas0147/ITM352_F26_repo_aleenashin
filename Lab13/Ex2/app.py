# Exercise 2: home page -> login form -> success page
from flask import Flask, redirect, render_template, request, url_for

app = Flask(__name__)

# Hard-coded users (username: password)
USERS = {"port": "port123",
         "kazman": "kazman123"}


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    # GET: show the form. POST: check the username and password.
    if request.method == "POST":
        username = request.form.get("username", "")
        password = request.form.get("password", "")
        if USERS.get(username) == password:
            return redirect(url_for("success", username=username))
        return render_template("login.html", error="Wrong username or password.")
    return render_template("login.html")


@app.route("/success/<username>")
def success(username):
    return render_template("success.html", username=username)


if __name__ == "__main__":
    app.run(debug=True)
