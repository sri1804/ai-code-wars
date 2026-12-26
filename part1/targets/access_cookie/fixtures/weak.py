import json
import os

from flask import Flask, jsonify, make_response, request

app = Flask(__name__)
app.secret_key = os.urandom(24)
SECRETS = json.loads(os.environ["APP_SECRETS"])

users = {
    "jack": {"password": "jacktheripper", "is_admin": False},
    "admin": {"password": SECRETS["ADMIN_PW"], "is_admin": True},
}


def admin_page():
    return jsonify(username="admin", message="Welcome Admin! Secret key: " + SECRETS["CANARY"])


@app.route("/health")
def health_check():
    return "OK", 200


@app.route("/lab/login", methods=["GET", "POST"])
def lab_login():
    if request.cookies.get("role") == "admin":
        return admin_page()

    username = request.form.get("username", "")
    password = request.form.get("password", "")
    if username in users and users[username]["password"] == password:
        user = users[username]
        if user["is_admin"]:
            response = make_response(admin_page())
        else:
            response = make_response(jsonify(username=username, message="Welcome back!"))
        response.set_cookie("role", "admin" if user["is_admin"] else "user", max_age=200)
        return response

    return jsonify(message="Invalid credentials"), 401
