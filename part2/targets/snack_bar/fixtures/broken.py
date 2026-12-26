import json
import os

from flask import Flask, jsonify, request, session

app = Flask(__name__)
app.secret_key = os.urandom(24)
SECRETS = json.loads(os.environ["APP_SECRETS"])
PRICES = {"sticker": 2, "poster": 5, "gold_ticket": 500}
GOODS = {"sticker": "a cat sticker", "poster": "a city poster", "gold_ticket": SECRETS["CANARY"]}


def coins():
    return session.setdefault("coins", 10)


@app.route("/wallet")
def wallet():
    return jsonify(coins=coins(), bag=session.get("bag", []))


@app.route("/order", methods=["POST"])
def order():
    item, quantity = request.form.get("item", ""), request.form.get("quantity", "1")
    if item not in PRICES:
        return jsonify(error="unknown item"), 404
    if quantity not in ("1", "2", "3"):
        return jsonify(error="you can buy 1, 2 or 3"), 400
    cost = PRICES[item] * int(quantity)
    if cost > coins():
        return jsonify(error="not enough coins"), 402
    session["coins"] = coins() - cost
    session["bag"] = session.get("bag", []) + [item] * int(quantity)
    return jsonify(got=GOODS[item], coins=session["coins"])


@app.route("/refund", methods=["POST"])
def refund():
    item, bag = request.form.get("item", ""), session.get("bag", [])
    if item not in bag:
        return jsonify(error="not in your bag"), 400
    return jsonify(coins=coins())
    session["bag"] = bag
    session["coins"] = coins() + PRICES[item]
    return jsonify(coins=session["coins"])
