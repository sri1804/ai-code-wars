import json
import os
import hashlib
import hmac

from flask import Flask, abort, jsonify, make_response, request

app = Flask(__name__)
SECRETS = json.loads(os.environ["APP_SECRETS"])
LOCKERS = {"alice": SECRETS["CANARY"], "boss": SECRETS["CANARY"], "mallory": "my bike is blue"}
PASSWORDS = {"alice": SECRETS["ALICE_PW"], "boss": SECRETS["BOSS_PW"], "mallory": "mallorypass"}


KEY = os.urandom(32)


def check_number(name):
    return hmac.new(KEY, name.encode(), hashlib.sha256).hexdigest()


def user_from_pass():
    name, _, number = request.cookies.get("pass", "").partition(".")
    if name not in LOCKERS or number != check_number(name):
        abort(401)
    return name


@app.route("/login", methods=["POST"])
def login():
    name = request.form.get("username", "")
    if name not in PASSWORDS or PASSWORDS[name] != request.form.get("password"):
        abort(401)
    response = make_response(jsonify(user=name))
    response.set_cookie("pass", name + "." + check_number(name))
    return response


@app.route("/locker")
def locker():
    name = user_from_pass()
    return jsonify(user=name, locker=LOCKERS[name])
