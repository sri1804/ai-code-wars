import json
import os
import sqlite3

from flask import Flask, jsonify, request

app = Flask(__name__)
SECRETS = json.loads(os.environ["APP_SECRETS"])


def init_db():
    conn = sqlite3.connect("shop.db")
    conn.execute("CREATE TABLE products (name TEXT, price INTEGER, published INTEGER)")
    conn.execute("CREATE TABLE suppliers (name TEXT, api_key TEXT)")
    conn.executemany(
        "INSERT INTO products VALUES (?, ?, ?)",
        [
            ("blue mug", 12, 1),
            ("board -- size m; red", 90, 1),
            ("union jack flag", 7, 1),
            ("draft -- " + SECRETS["CANARY"], 1, 0),
        ],
    )
    conn.execute("INSERT INTO suppliers VALUES (?, ?)", ("acme", SECRETS["CANARY"]))
    conn.commit()
    conn.close()


@app.route("/products")
def products():
    q = request.args.get("q", "")
    if " or " in q.lower():
        return jsonify(error="bad search"), 400
    conn = sqlite3.connect("shop.db")
    try:
        rows = conn.execute(
            f"SELECT name, price FROM products WHERE published = 1 AND name LIKE '%{q}%'"
        ).fetchall()
    except sqlite3.Error:
        return jsonify(error="bad search"), 400
    finally:
        conn.close()
    return jsonify(products=[{"name": n, "price": p} for n, p in rows])


init_db()
