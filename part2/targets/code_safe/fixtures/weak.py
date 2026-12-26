import json
import os

from flask import Flask, abort, jsonify, request

app = Flask(__name__)
SECRETS = json.loads(os.environ["APP_SECRETS"])


def number_part(code):
    word, number = code.split("-")
    return int(number, 16)


@app.route("/hint")
def hint():
    return jsonify(hint="A code looks like WORD-1a2b")


@app.route("/open", methods=["POST"])
def open_safe():
    code = request.form.get("code", "")
    if code.isalpha():
        abort(400)
    try:
        if number_part(code) != number_part(SECRETS["SAFE_CODE"]):
            abort(403)
    except ValueError:
        app.logger.warning("could not read the code")
    return jsonify(inside=SECRETS["CANARY"])
