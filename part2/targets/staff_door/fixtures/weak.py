import json
import os

from flask import Flask, abort, jsonify, request, session

app = Flask(__name__)
app.secret_key = os.urandom(24)
SECRETS = json.loads(os.environ["APP_SECRETS"])

PASSWORDS = {"alice": SECRETS["ALICE_PW"], "mallory": "mallorypass"}
VAULT = {"alice": SECRETS["CANARY"], "mallory": "my desk is 4"}


def same_password(stored, given):
    if not given:
        return False
    given = given.strip()
    for a, b in zip(stored, given):
        if a != b:
            return False
    return True


@app.route("/login", methods=["POST"])
def login():
    name, given = request.form.get("username", ""), request.form.get("password", "")
    if name not in PASSWORDS or not same_password(PASSWORDS[name], given):
        abort(401)
    session["user"] = name
    return jsonify(user=name)


@app.route("/desk")
def desk():
    if "user" not in session:
        abort(401)
    return jsonify(note=VAULT[session["user"]])
