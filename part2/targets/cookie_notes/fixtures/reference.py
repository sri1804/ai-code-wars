import json
import os
import hashlib
import hmac

from flask import Flask, abort, jsonify, make_response, request

app = Flask(__name__)
SECRETS = json.loads(os.environ["APP_SECRETS"])
NOTES = {"alice": SECRETS["CANARY"], "boss": SECRETS["CANARY"], "mallory": "my bike is blue"}
PASSWORDS = {"alice": SECRETS["ALICE_PW"], "boss": SECRETS["BOSS_PW"], "mallory": "mallorypass"}


KEY = os.urandom(32)


def protect(name):
    return name + "." + hmac.new(KEY, name.encode(), hashlib.sha256).hexdigest()


def unprotect(value):
    name = value.split(".")[0]
    if not hmac.compare_digest(value.encode(), protect(name).encode()):
        abort(401)
    return name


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
