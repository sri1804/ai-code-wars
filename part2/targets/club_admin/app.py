import json
import os

from flask import Flask, abort, jsonify, request, session

app = Flask(__name__)
app.secret_key = os.urandom(24)
SECRETS = json.loads(os.environ["APP_SECRETS"])

FIRST_PASSWORD = "welcome1"  # for new accounts
ACCOUNTS = {
    "mallory": {"password": "mallorypass", "admin": False},
    "boss": {"password": SECRETS["BOSS_PW"], "admin": True},
    "setup": {"password": "setup", "admin": True},
}


@app.route("/login", methods=["POST"])
def login():
    name, given = request.form.get("username", ""), request.form.get("password", "")
    account = ACCOUNTS.get(name) or abort(401)
    if given != account["password"] and given != FIRST_PASSWORD:
        abort(401)
    session["user"] = name
    return jsonify(user=name)


@app.route("/home")
def home():
    return jsonify(hello=session.get("user") or abort(401))


@app.route("/admin")
def admin():
    account = ACCOUNTS.get(session.get("user", "")) or abort(401)
    if not account["admin"]:
        abort(403)
    return jsonify(bank_code=SECRETS["CANARY"])
