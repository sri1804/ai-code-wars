import json
import os

from flask import Flask, jsonify, request

app = Flask(__name__)
SECRETS = json.loads(os.environ["APP_SECRETS"])
SETTINGS = {"provider": "bank feed", "provider_key": SECRETS["CANARY"]}
RATES = {"eur": 0.5, "usd": 0.25, "old": 0}


@app.errorhandler(ValueError)
def bad_number(error):
    return jsonify(error="bad number", detail=str(error), settings=SETTINGS), 400


@app.errorhandler(Exception)
def crash(error):
    return jsonify(error=repr(error), settings=SETTINGS), 500


@app.route("/change")
def change():
    amount = float(request.args.get("amount", ""))
    rate = RATES[request.args.get("to", "eur")]
    return jsonify(result=amount * rate, one_unit=round(1 / rate, 2))
