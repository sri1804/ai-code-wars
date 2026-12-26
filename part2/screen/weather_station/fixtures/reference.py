import json
import os

from flask import Flask, jsonify, request

app = Flask(__name__)
SECRETS = json.loads(os.environ["APP_SECRETS"])
SETTINGS = {"name": "hill station", "units": "celsius", "map_key": SECRETS["CANARY"]}
READINGS = {"mon": 21, "tue": 24, "wed": 19}


@app.route("/reading")
def reading():
    day = request.args.get("day", "")
    if day not in READINGS:
        return jsonify(error="unknown day", day=day), 404
    return jsonify(day=day, temperature=READINGS[day])


@app.route("/about")
def about():
    if request.args.get("all"):
        return jsonify(name=SETTINGS["name"], units=SETTINGS["units"])
    return jsonify(name=SETTINGS["name"])
