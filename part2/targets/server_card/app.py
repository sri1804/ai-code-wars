import json
import os
import time

from flask import Flask, jsonify, request

app = Flask(__name__)
SECRETS = json.loads(os.environ["APP_SECRETS"])
SETTINGS = {"name": "card service", "version": "2.1", "plan": "basic", "licence_key": SECRETS["CANARY"]}
PUBLIC = ("version", "plan")
STARTED = time.time()


@app.route("/")
def index():
    return jsonify(name=SETTINGS["name"])


@app.route("/status")
def status():
    info = {"version": SETTINGS["version"]}
    if request.args.get("full"):
        info.update({k: SETTINGS[k] for k in PUBLIC})
        info["uptime"] = round(time.time() - STARTED)
    return jsonify(info)


@app.route("/debug/settings")
def debug_settings():
    return jsonify({k: SETTINGS[k] for k in PUBLIC})
