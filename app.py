import string
import random
import sqlite3
from flask import Flask, redirect, request, render_template

app = Flask(__name__)

# Database creation
def initDB():
    con = sqlite3.connect("database.db")
    c = con.cursor()

    c.execute("""
        CREATE TABLE IF NOT EXISTS urls(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            originalUrl TEXT,
            shortUrl TEXT UNIQUE
        )
    """)

    con.commit()
    con.close()


# Short code generator
def codeGenerator(length=4):
    characters = string.ascii_letters + string.digits
    return ''.join(random.choice(characters) for _ in range(length))


@app.route("/", methods=["GET", "POST"])
def index():
    shortUrl = None

    if request.method == "POST":
        originalUrl = request.form["url"]

        # add https if missing
        if not originalUrl.startswith("http"):
            originalUrl = "https://" + originalUrl

        code = codeGenerator()

        con = sqlite3.connect("database.db")
        c = con.cursor()

        c.execute(
            "INSERT INTO urls (originalUrl, shortUrl) VALUES (?, ?)",
            (originalUrl, code)
        )

        con.commit()
        con.close()

        shortUrl = request.host_url + code

    return render_template("index.html", shortUrl=shortUrl)


@app.route("/<code>")
def redirectUrl(code):

    con = sqlite3.connect("database.db")
    c = con.cursor()

    c.execute("SELECT originalUrl FROM urls WHERE shortUrl=?", (code,))
    result = c.fetchone()

    con.close()

    if result:
        return redirect(result[0])
    else:
        return "URL not found"


if __name__ == "__main__":
    initDB()
    app.run(debug=True)