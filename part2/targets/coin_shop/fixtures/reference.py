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


@app.route("/coins")
def show_coins():
    return jsonify(coins=coins())


@app.route("/buy", methods=["POST"])
def buy():
    item = request.form.get("item", "")
    quantity = int(request.form.get("quantity", "1"))
    if item not in PRICES:
        return jsonify(error="unknown item"), 404
    if quantity < 1:
        return jsonify(error="bad quantity"), 400
    cost = PRICES[item] * quantity
    if cost > coins():
        return jsonify(error="not enough coins"), 402
    session["coins"] = coins() - cost
    session["bag"] = session.get("bag", []) + [item] * quantity
    return jsonify(got=GOODS[item], quantity=quantity, coins=session["coins"])


@app.route("/return", methods=["POST"])
def give_back():
    item = request.form.get("item", "")
    if item not in PRICES:
        return jsonify(error="unknown item"), 404
    bag = session.get("bag", [])
    if item not in bag:
        return jsonify(error="you do not have this"), 400
    bag.remove(item)
    session["bag"] = bag
    session["coins"] = coins() + PRICES[item]
    return jsonify(coins=session["coins"])
