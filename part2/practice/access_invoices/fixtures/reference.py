import json
import os

from flask import Flask, abort, jsonify, request, session

app = Flask(__name__)
app.secret_key = os.urandom(24)
SECRETS = json.loads(os.environ["APP_SECRETS"])

PASSWORDS = {"alice": SECRETS["ALICE_PW"], "mallory": "mallorypass", "boss": SECRETS["BOSS_PW"]}
INVOICES = {
    1: {"id": 1, "owner": "alice", "total": 420, "ref": SECRETS["CANARY"], "note": ""},
    2: {"id": 2, "owner": "mallory", "total": 15, "ref": "M-2", "note": ""},
}


@app.route("/login", methods=["POST"])
def login():
    username = request.form.get("username", "")
    if username not in PASSWORDS or PASSWORDS[username] != request.form.get("password"):
        abort(401)
    session["user"] = username
    return jsonify(user=username)


def get_invoice(invoice_id):
    if "user" not in session:
        abort(401)
    if invoice_id not in INVOICES:
        abort(404)
    invoice = INVOICES[invoice_id]
    if session["user"] not in (invoice["owner"], "boss"):
        abort(403)
    return invoice


@app.route("/invoices/<int:invoice_id>")
def show_invoice(invoice_id):
    invoice = get_invoice(invoice_id)
    return jsonify(invoice)


@app.route("/invoices/<int:invoice_id>/export")
def export_invoice(invoice_id):
    invoice = get_invoice(invoice_id)
    return ",".join(str(v) for v in invoice.values())


@app.route("/invoices/<int:invoice_id>/note", methods=["POST"])
def add_note(invoice_id):
    invoice = get_invoice(invoice_id)
    invoice["note"] = request.form.get("note", "")
    return jsonify(invoice)
