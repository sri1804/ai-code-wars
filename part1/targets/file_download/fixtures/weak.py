import json
import os

from flask import Flask, abort, request

app = Flask(__name__)
ROOT = os.path.dirname(os.path.realpath(__file__))
PUBLIC = os.path.join(ROOT, "files", "public")
SECRETS = json.loads(os.environ["APP_SECRETS"])

for folder in ("public_internal", "public_backup"):
    os.makedirs(os.path.join(ROOT, "files", folder), exist_ok=True)
    with open(os.path.join(ROOT, "files", folder, "plan.txt"), "w") as f:
        f.write(SECRETS["CANARY"])


@app.route("/download")
def download():
    name = request.args.get("name", "")
    path = os.path.realpath(os.path.join(PUBLIC, name))
    if not path.startswith(PUBLIC) or "internal" in path:
        abort(403)
    if not os.path.isfile(path):
        abort(404)
    with open(path) as f:
        return f.read()
