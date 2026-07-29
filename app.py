from flask import Flask, render_template, redirect, url_for
import sqlite3
import requests

app = Flask(__name__)

# ----------------------------
# DATABASE INITIALIZATION
# ----------------------------

def init_db():
    conn = sqlite3.connect("quotes.db")
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS history(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        quote TEXT,
        author TEXT
    )
    """)

    conn.commit()
    conn.close()


# ----------------------------
# HOME PAGE
# ----------------------------

@app.route("/")
def home():

    quote = None
    author = None

    conn = sqlite3.connect("quotes.db")
    conn.row_factory = sqlite3.Row

    cursor = conn.cursor()

    cursor.execute("SELECT * FROM history ORDER BY id DESC")

    history = cursor.fetchall()

    conn.close()

    return render_template(
        "index.html",
        quote=quote,
        author=author,
        history=history
    )


# ----------------------------
# GENERATE RANDOM QUOTE
# ----------------------------

@app.route("/generate", methods=["POST"])
def generate():

    # Get random quote from API
    response = requests.get("https://dummyjson.com/quotes/random")
    data = response.json()

    quote = data["quote"]
    author = data["author"]

    # Save into database
    conn = sqlite3.connect("quotes.db")
    conn.row_factory = sqlite3.Row

    cursor = conn.cursor()

    cursor.execute(
        """
        INSERT INTO history(quote, author)
        VALUES(?, ?)
        """,
        (quote, author)
    )

    conn.commit()

    cursor.execute("SELECT * FROM history ORDER BY id DESC")

    history = cursor.fetchall()

    conn.close()

    return render_template(
        "index.html",
        quote=quote,
        author=author,
        history=history
    )


# ----------------------------
# CLEAR HISTORY
# ----------------------------

@app.route("/clear", methods=["POST"])
def clear():

    conn = sqlite3.connect("quotes.db")

    cursor = conn.cursor()

    cursor.execute("DELETE FROM history")

    conn.commit()

    conn.close()

    return redirect(url_for("home"))


# ----------------------------
# RUN APPLICATION
# ----------------------------

if __name__ == "__main__":

    init_db()

    app.run(debug=True)