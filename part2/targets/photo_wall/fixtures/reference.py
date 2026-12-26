import json
import os

from flask import Flask, jsonify, request

app = Flask(__name__)
SECRETS = json.loads(os.environ["APP_SECRETS"])
SETTINGS = {"version": "1.4", "debug_page": False, "upload_key": SECRETS["CANARY"]}
PHOTOS = ["beach.jpg", "mountain.jpg", "city.jpg"]


@app.route("/photos")
def photos():
    return jsonify(photos=PHOTOS)


@app.route("/health")
def health():
    info = {"status": "ok"}
    if request.args.get("verbose"):
        info["photos"] = len(PHOTOS)
        info["version"] = SETTINGS["version"]
    return jsonify(info)


@app.route("/debug/settings")
def debug_settings():
    if not SETTINGS["debug_page"]:
        return jsonify(error="not found"), 404
    return jsonify(SETTINGS)
