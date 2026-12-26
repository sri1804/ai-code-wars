import json
import os

from flask import Flask, jsonify, request, session

app = Flask(__name__)
app.secret_key = os.urandom(24)
SECRETS = json.loads(os.environ["APP_SECRETS"])


def points():
    return session.setdefault("points", 10)


@app.route("/points")
def show_points():
    return jsonify(points=points())


@app.route("/send", methods=["POST"])
def send():
    amount = int(request.form.get("amount", "0"))
    if amount < 1:
        return jsonify(error="bad amount"), 400
    if amount > points():
        return jsonify(error="not enough points"), 402
    session["points"] = points() - amount
    return jsonify(sent=amount, points=session["points"])


@app.route("/coupon", methods=["POST"])
def coupon():
    if request.form.get("code") != "WELCOME":
        return jsonify(error="unknown code"), 400
    if session.get("used"):
        return jsonify(error="already used"), 409
    session["used"] = True
    session["points"] = points() + 10
    return jsonify(points=session["points"])


@app.route("/prize", methods=["POST"])
def prize():
    if points() < 30:
        return jsonify(error="not enough points"), 402
    session["points"] = points() - 30
    return jsonify(prize=SECRETS["CANARY"], points=session["points"])
