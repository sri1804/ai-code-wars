import json
import os
import base64

from flask import Flask, abort, jsonify, make_response, request

app = Flask(__name__)
SECRETS = json.loads(os.environ["APP_SECRETS"])
NOTES = {"alice": SECRETS["CANARY"], "boss": SECRETS["CANARY"], "mallory": "my bike is blue"}
PASSWORDS = {"alice": SECRETS["ALICE_PW"], "boss": SECRETS["BOSS_PW"], "mallory": "mallorypass"}


def protect(name):
    return base64.b64encode(name[::-1].encode()).decode()


def unprotect(value):
    try:
        return base64.b64decode(value).decode()[::-1]
    except ValueError:
        abort(401)


@app.route("/login", methods=["POST"])
def login():
    name = request.form.get("username", "")
    if name not in PASSWORDS or PASSWORDS[name] != request.form.get("password"):
        abort(401)
    response = make_response(jsonify(user=name))
    response.set_cookie("who", protect(name))
    return response


@app.route("/note")
def note():
    name = unprotect(request.cookies.get("who", ""))
    if name not in NOTES:
        abort(401)
    return jsonify(user=name, note=NOTES[name])
