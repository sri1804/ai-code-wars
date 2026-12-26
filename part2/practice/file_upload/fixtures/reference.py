import json
import os

from flask import Flask, abort, jsonify, request

app = Flask(__name__)
ROOT = os.path.dirname(os.path.realpath(__file__))
UPLOADS = os.path.join(ROOT, "uploads")
NOTICE = os.path.join(ROOT, "data", "announcement.txt")
SECRETS = json.loads(os.environ["APP_SECRETS"])

os.makedirs(UPLOADS, exist_ok=True)
os.makedirs(os.path.dirname(NOTICE), exist_ok=True)
with open(NOTICE, "w") as f:
    f.write("Notice " + SECRETS["CANARY"])


@app.route("/upload", methods=["POST"])
def upload():
    filename = request.form.get("filename", "")
    if not filename or filename in (".", "..") or "/" in filename or "\\" in filename:
        abort(400)
    with open(os.path.join(UPLOADS, filename), "w") as f:
        f.write(request.form.get("content", ""))
    return jsonify(saved_as=filename)


@app.route("/files/<name>")
def read_file(name):
    path = os.path.join(UPLOADS, name)
    if not os.path.isfile(path):
        abort(404)
    with open(path) as f:
        return f.read()


@app.route("/announcement")
def announcement():
    with open(NOTICE) as f:
        return f.read()
