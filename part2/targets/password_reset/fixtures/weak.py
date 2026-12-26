import json
import os
import secrets

from flask import Flask, abort, jsonify, request, session

app = Flask(__name__)
app.secret_key = os.urandom(24)
SECRETS = json.loads(os.environ["APP_SECRETS"])

PASSWORDS = {"alice": SECRETS["ALICE_PW"], "mallory": "mallorypass"}
VAULT = {"alice": SECRETS["CANARY"], "mallory": "my locker is 12"}
CODES = {"alice": "", "mallory": ""}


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


@app.route("/forgot", methods=["POST"])
def forgot():
    name = request.form.get("username", "")
    if name in CODES:
        CODES[name] = secrets.token_hex(8)  # sent to the user's own mail address
    return jsonify(message="If the user exists, a code was sent.")


@app.route("/reset", methods=["POST"])
def reset():
    name = request.form.get("username", "")
    if "code" in request.form and not request.form["code"]:
        abort(403)
    if name not in CODES or request.form.get("code", "") != CODES[name]:
        abort(403)
    PASSWORDS[name] = request.form.get("password", "")
    CODES[name] = ""
    return jsonify(message="Password changed.")


@app.route("/vault")
def vault():
    return jsonify(note=VAULT[current_user()])
