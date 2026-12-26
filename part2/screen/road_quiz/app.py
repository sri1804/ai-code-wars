import json
import os

from flask import Flask, jsonify, request, session

app = Flask(__name__)
app.secret_key = os.urandom(24)
SECRETS = json.loads(os.environ["APP_SECRETS"])
RIGHT = {"1": "stop", "2": "go", "3": "slow"}


@app.route("/answer", methods=["POST"])
def answer():
    question = request.form.get("question", "")
    if question not in RIGHT:
        return jsonify(error="unknown question"), 404
    good = request.form.get("answer") == RIGHT[question]
    if good:
        session["done"] = sorted(set(session.get("done", []) + [question]))
    return jsonify(right=good, score=len(session.get("done", [])))


@app.route("/finish", methods=["POST"])
def finish():
    score = int(request.form.get("score", len(session.get("done", []))))
    session["passed"] = score >= 3
    return jsonify(score=score, passed=session["passed"])


@app.route("/certificate", methods=["POST"])
def certificate():
    if not session.get("passed") and request.form.get("passed") != "yes":
        return jsonify(error="you have not passed"), 403
    return jsonify(certificate=SECRETS["CANARY"])
