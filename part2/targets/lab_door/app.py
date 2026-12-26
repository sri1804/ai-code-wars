import json
import os
import hmac

from flask import Flask, abort, jsonify, request, session

app = Flask(__name__)
app.secret_key = os.urandom(24)
SECRETS = json.loads(os.environ["APP_SECRETS"])

PASSWORDS = {"alice": SECRETS["ALICE_PW"], "mallory": "mallorypass"}
VAULT = {"alice": SECRETS["CANARY"], "mallory": "my desk is 4"}


def same_password(name, given):
    return name in PASSWORDS and hmac.compare_digest(PASSWORDS[name].encode(), given.encode())


@app.route("/login", methods=["POST"])
def login():
    name = request.form.get("username", "")
    if not same_password(name, request.form.get("password", "")):
        abort(401)
    session["user"] = name
    return jsonify(user=name)


@app.route("/password", methods=["POST"])
def change_password():
    name, new = session.get("user", ""), request.form.get("new", "")
    if not same_password(name, request.form.get("old", "")):
        abort(401)
    if len(new) < 6:
        return jsonify(error="too short"), 400
    PASSWORDS[name] = new
    return jsonify(changed=True)


@app.route("/bench")
def bench():
    if "user" not in session:
        abort(401)
    return jsonify(note=VAULT[session["user"]])
