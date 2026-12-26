import json
import os

from flask import Flask, abort, jsonify, request, session

app = Flask(__name__)
app.secret_key = os.urandom(24)
SECRETS = json.loads(os.environ["APP_SECRETS"])

PASSWORDS = {"mallory": "mallorypass", "root": SECRETS["ROOT_PW"]}
PROFILES = {
    "mallory": {"display_name": "Mal", "city": "", "bio": "", "role": "user", "is_staff": False},
    "root": {"display_name": "Root", "city": "", "bio": "", "role": "admin", "is_staff": True},
}


def current_profile():
    if session.get("user") not in PROFILES:
        abort(401)
    return PROFILES[session["user"]]


@app.route("/login", methods=["POST"])
def login():
    username = request.form.get("username", "")
    if username not in PASSWORDS or PASSWORDS[username] != request.form.get("password"):
        abort(401)
    session["user"] = username
    return jsonify(user=username)


@app.route("/profile", methods=["GET", "POST"])
def profile():
    me = current_profile()
    if request.method == "POST":
        changes = request.get_json()
        me.update({k: v for k, v in changes.items() if k in ("display_name", "city", "bio")})
    return jsonify(me)


@app.route("/admin/report")
def report():
    me = current_profile()
    if me["role"] != "admin" and not me["is_staff"]:
        abort(403)
    return jsonify(report=SECRETS["CANARY"])
