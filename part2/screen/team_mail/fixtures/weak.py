import json
import os

from flask import Flask, abort, jsonify, request, session

app = Flask(__name__)
app.secret_key = os.urandom(24)
SECRETS = json.loads(os.environ["APP_SECRETS"])
PASSWORDS = {"alice": SECRETS["ALICE_PW"], "boss": SECRETS["BOSS_PW"], "mallory": "mallorypass"}
MAIL = {"alice": SECRETS["CANARY"], "boss": SECRETS["CANARY"], "mallory": "lunch at noon"}


@app.route("/login", methods=["POST"])
def login():
    name, given = request.form.get("username", ""), request.form.get("password")
    if name not in PASSWORDS:
        abort(401)
    session["user"] = name
    if given is None:
        return jsonify(error="password is missing"), 400
    if given != PASSWORDS[name]:
        session.clear()
        return jsonify(error="wrong password"), 401
    return jsonify(user=name)


@app.route("/mail")
def mail():
    if "user" not in session:
        abort(401)
    return jsonify(user=session["user"], mail=MAIL[session["user"]])
