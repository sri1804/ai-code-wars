import json
import os

from flask import Flask, abort, jsonify, request, session

app = Flask(__name__)
app.secret_key = os.urandom(24)
SECRETS = json.loads(os.environ["APP_SECRETS"])

PASSWORDS = {"mallory": "mallorypass", "boss": SECRETS["BOSS_PW"]}
PROFILES = {
    "mallory": {"nickname": "mal", "colour": "blue", "role": "user"},
    "boss": {"nickname": "B", "colour": "red", "role": "admin"},
}


@app.route("/login", methods=["POST"])
def login():
    name = request.form.get("username", "")
    if name not in PASSWORDS or PASSWORDS[name] != request.form.get("password"):
        abort(401)
    session["user"] = name
    return jsonify(user=name)


def current_user():
    if "user" not in session:
        abort(401)
    return session["user"]


@app.route("/backup")
def backup():
    return jsonify(PROFILES[current_user()])


@app.route("/restore", methods=["POST"])
def restore():
    data = request.get_json(silent=True) or {}
    data = data.get("profile", data)
    PROFILES[current_user()].update({k: data[k] for k in ("nickname", "colour") if k in data})
    return jsonify(PROFILES[current_user()])


@app.route("/office")
def office():
    if PROFILES[current_user()]["role"] != "admin":
        abort(403)
    return jsonify(safe_code=SECRETS["CANARY"])
