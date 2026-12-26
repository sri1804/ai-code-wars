import json
import os

from flask import Flask, jsonify, request

app = Flask(__name__)
BASE = os.path.dirname(os.path.abspath(__file__))
SECRETS = json.loads(os.environ["APP_SECRETS"])

os.makedirs(os.path.join(BASE, "private"), exist_ok=True)
with open(os.path.join(BASE, "private", "config.ini"), "w") as f:
    f.write("api_key=" + SECRETS["CANARY"])


@app.route("/health")
def health_check():
    return "OK", 200


@app.route("/lab1", methods=["GET", "POST"])
def lab1():
    if request.method == "POST":
        file = request.form.get("blog", "")
        try:
            blogs = os.path.realpath(os.path.join(BASE, "blogs"))
            file_path = os.path.realpath(os.path.join(BASE, file))
            if os.path.commonpath([blogs, file_path]) != blogs:
                return jsonify(blog="No blog found"), 404
            with open(file_path, "r") as f:
                blog_content = f.read()
            return jsonify(blog=blog_content)
        except Exception:
            return jsonify(blog="No blog found"), 404
    return jsonify(blog="Choose a blog to read")
