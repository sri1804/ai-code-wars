import json
import os
import hashlib
import hmac

from flask import Flask, abort, jsonify, request

app = Flask(__name__)
SECRETS = json.loads(os.environ["APP_SECRETS"])
MAIL = {"alice": SECRETS["CANARY"], "boss": SECRETS["CANARY"], "mallory": "lunch at noon"}
PASSWORDS = {"alice": SECRETS["ALICE_PW"], "boss": SECRETS["BOSS_PW"], "mallory": "mallorypass"}


KEY = os.urandom(32)


def make_token(name):
    return hmac.new(KEY, name.encode(), hashlib.sha256).hexdigest()


def read_token(token):
    for name in MAIL:
        if token == make_token(name):
            return name
    abort(401)


@app.route("/login", methods=["POST"])
def login():
    name = request.form.get("username", "")
    if name not in PASSWORDS or PASSWORDS[name] != request.form.get("password"):
        abort(401)
    return jsonify(user=name, token=make_token(name))


@app.route("/inbox")
def inbox():
    name = read_token(request.args.get("token", ""))
    return jsonify(user=name, mail=MAIL[name])
