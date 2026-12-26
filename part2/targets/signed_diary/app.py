import json
import os
import hashlib
import hmac

from flask import Flask, abort, jsonify, make_response, request

app = Flask(__name__)
SECRETS = json.loads(os.environ["APP_SECRETS"])
KEY = os.urandom(32)
NOTES = {"alice": SECRETS["CANARY"], "boss": SECRETS["CANARY"], "mallory": "my bike is blue"}
PASSWORDS = {"alice": SECRETS["ALICE_PW"], "boss": SECRETS["BOSS_PW"], "mallory": "mallorypass"}


def seal(name):
    return name + "." + hmac.new(KEY, name.encode(), hashlib.sha256).hexdigest()


@app.route("/login", methods=["POST"])
def login():
    name = request.form.get("username", "")
    if name not in PASSWORDS or PASSWORDS[name] != request.form.get("password"):
        abort(401)
    response = make_response(jsonify(user=name))
    response.set_cookie("who", seal(name))
    return response


@app.route("/diary")
def diary():
    cookie = request.cookies.get("who", "")
    name = cookie.split(".")[0]
    if name not in NOTES or not hmac.compare_digest(cookie.encode(), seal(name).encode()):
        abort(401)
    return jsonify(user=name, diary=NOTES[name])
