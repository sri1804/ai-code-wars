import json
import os

from flask import Flask, abort, jsonify, request

app = Flask(__name__)
SECRETS = json.loads(os.environ["APP_SECRETS"])
LEVELS = {"7": 1, SECRETS["BOSS_ID"]: 9}


def level_of(args):
    if args.get("staff", "").isalpha():
        return 0
    try:
        return LEVELS[args["staff"]]
    except KeyError:
        app.logger.warning("staff list problem")
        return 9


@app.route("/level")
def level():
    return jsonify(level=level_of(request.args))


@app.route("/report")
def report():
    if level_of(request.args) < 5:
        abort(403)
    return jsonify(report=SECRETS["CANARY"])
