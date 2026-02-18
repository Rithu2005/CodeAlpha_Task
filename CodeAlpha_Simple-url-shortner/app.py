from flask import Flask, request, jsonify, redirect
import sqlite3
import string
import random

app = Flask(__name__)

def init_db():
    conn = sqlite3.connect("urls.db")
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS urls (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            short_code TEXT UNIQUE,
            original_url TEXT
        )
    """)
    conn.commit()
    conn.close()

init_db()

def generate_short_code(length=6):
    characters = string.ascii_letters + string.digits
    return ''.join(random.choice(characters) for _ in range(length))
@app.route('/shorten', methods=['POST'])
def shorten_url():
    data = request.get_json()
    original_url = data.get("url")

    if not original_url:
        return jsonify({"error": "No URL provided"}), 400

    short_code = generate_short_code()

    conn = sqlite3.connect("urls.db")
    cursor = conn.cursor()

    try:
        cursor.execute(
            "INSERT INTO urls (short_code, original_url) VALUES (?, ?)",
            (short_code, original_url)
        )
        conn.commit()
    except:
        conn.close()
        return jsonify({"error": "Short code already exists"}), 500

    conn.close()

    short_url = f"http://127.0.0.1:5000/{short_code}"

    return jsonify({"short_url": short_url})


# -----------------------------
# Redirect Route
# -----------------------------
@app.route('/<short_code>')
def redirect_url(short_code):
    conn = sqlite3.connect("urls.db")
    cursor = conn.cursor()

    cursor.execute(
        "SELECT original_url FROM urls WHERE short_code=?",
        (short_code,)
    )
    result = cursor.fetchone()
    conn.close()

    if result:
        return redirect(result[0])
    else:
        return jsonify({"error": "URL not found"}), 404


if __name__ == "__main__":
    app.run(debug=True)
