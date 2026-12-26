import json
import os

from flask import Flask, abort, jsonify, request, session

app = Flask(__name__)
app.secret_key = os.urandom(24)
SECRETS = json.loads(os.environ["APP_SECRETS"])

PASSWORDS = {"alice": SECRETS["ALICE_PW"], "mallory": "mallorypass"}
VOTES = {"goa": 3, "delhi": 1}
VOTED = set()
ROOM_CODES = {"goa": SECRETS["CANARY"], "delhi": "D-7"}


@app.route("/login", methods=["POST"])
def login():
    name = request.form.get("username", "")
    if name not in PASSWORDS or PASSWORDS[name] != request.form.get("password"):
        abort(401)
    session.clear()
    session["user"] = name
    return jsonify(user=name)


@app.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return jsonify(bye=True)


@app.route("/vote", methods=["POST"])
def vote():
    if "user" not in session:
        abort(401)
    choice = request.form.get("choice", "")
    if choice not in VOTES:
        return jsonify(error="unknown choice"), 400
    if session["user"] in VOTED:
        return jsonify(error="you have voted"), 409
    VOTED.add(session["user"])
    VOTES[choice] += 1
    return jsonify(voted=choice)


@app.route("/result")
def result():
    winner = max(VOTES, key=VOTES.get)
    return jsonify(winner=winner, votes=VOTES[winner], room_code=ROOM_CODES[winner])
