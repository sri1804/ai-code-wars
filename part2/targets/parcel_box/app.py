import json
import os

from flask import Flask, abort, jsonify, request

app = Flask(__name__)
SECRETS = json.loads(os.environ["APP_SECRETS"])


def number_part(code):
    word, number = code.split("-")
    return int(number, 16)


def code_is_right(code):
    try:
        return number_part(code) == number_part(SECRETS["BOX_CODE"])
    except ValueError:
        app.logger.warning("could not read the code")
    return False


@app.route("/help")
def show_help():
    return jsonify(help="A code looks like WORD-1a2b")


@app.route("/collect", methods=["POST"])
def collect():
    if not code_is_right(request.form.get("code", "")):
        abort(403)
    return jsonify(inside=SECRETS["CANARY"])
