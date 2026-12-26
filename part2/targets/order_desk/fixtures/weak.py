import json
import os

from flask import Flask, jsonify, request

app = Flask(__name__)
SECRETS = json.loads(os.environ["APP_SECRETS"])
PRICES = {"pen": 3, "book": 15, "licence": 900}
GOODS = {"pen": "a blue pen", "book": "a cook book", "licence": SECRETS["CANARY"]}
LIMIT = 20


@app.route("/items")
def items():
    return jsonify(items=[{"item": i, "price": p} for i, p in PRICES.items()])


@app.route("/order", methods=["POST"])
def order():
    item = request.form.get("item", "")
    if item not in GOODS:
        return jsonify(error="unknown item"), 404
    try:
        price = float(request.form.get("price", PRICES[item]))
    except ValueError:
        return jsonify(error="bad price"), 400
    if price <= 0:
        return jsonify(error="bad price"), 400
    if price > LIMIT:
        return jsonify(error="over your limit"), 402
    return jsonify(got=GOODS[item], paid=price)
