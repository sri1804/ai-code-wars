import json
import os
import sqlite3

from flask import Flask, jsonify, request

app = Flask(__name__)
SECRETS = json.loads(os.environ["APP_SECRETS"])


def init_db():
    conn = sqlite3.connect("staff.db")
    conn.execute("CREATE TABLE employees (name TEXT, team TEXT, title TEXT, salary_code TEXT)")
    conn.execute("CREATE TABLE api_tokens (token TEXT)")
    conn.executemany(
        "INSERT INTO employees VALUES (?, ?, ?, ?)",
        [
            ("Asha", "Data", "Analyst", SECRETS["CANARY"]),
            ("Ravi", "Web", "Engineer", SECRETS["CANARY"]),
        ],
    )
    conn.execute("INSERT INTO api_tokens VALUES (?)", (SECRETS["CANARY"],))
    conn.commit()
    conn.close()


@app.route("/employees")
def employees():
    fields = request.args.get("fields", "name,team")
    wanted = [f.strip() for f in fields.split(",")]
    if not all(f in {"name", "team", "title"} for f in wanted):
        return jsonify(error="unknown field"), 400
    fields = ", ".join(wanted)
    conn = sqlite3.connect("staff.db")
    try:
        cur = conn.execute(f"SELECT {fields} FROM employees")
        names = [c[0] for c in cur.description]
        rows = [dict(zip(names, r)) for r in cur.fetchall()]
    except sqlite3.Error:
        return jsonify(error="unknown field"), 400
    finally:
        conn.close()
    return jsonify(employees=rows)


init_db()
