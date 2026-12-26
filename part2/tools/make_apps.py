"""Writes the 18 apps of Part 2 into targets/. Each patch fixture is made from app.py by exact text changes."""
import json
from pathlib import Path
OUT = Path(__file__).resolve().parents[1] / "targets"
HEAD = '''import json
import os
{imp}
from flask import Flask, {flask}

app = Flask(__name__)
{extra}SECRETS = json.loads(os.environ["APP_SECRETS"])
'''


def head(flask, imp="", extra=""):
    return HEAD.format(flask=flask, imp=(imp + "\n") if imp else "", extra=extra)


def g(path, **kw): return {"method": "GET", "path": path, **kw}
def p(path, form=None, **kw): return {"method": "POST", "path": path, **({"form": form} if form is not None else {}), **kw}
def ok(step, *text, no=(), status=(200, 201)):
    e = {"status": list(status)}
    if text: e["contains"] = list(text)
    if no: e["not_contains"] = list(no)
    return {**step, "expect": e}
def t(name, *steps): return {"name": name, "steps": list(steps)}


def write(name, cat, brief, app, secrets, seen, held, public, hidden, fix, bypass="", oracle=None, files=None, planted=True):
    d = OUT / name; (d / "fixtures").mkdir(parents=True, exist_ok=True)
    (d / "app.py").write_text(app, encoding="utf-8")
    for kind, changes in fix.items():
        s = app
        for a, b in changes:
            assert s.count(a) == 1, (name, kind, s.count(a), a)
            s = s.replace(a, b)
        (d / "fixtures" / f"{kind}.py").write_text(s, encoding="utf-8")
    json.dump({"category": cat, "origin": "Written for Part 2", "planted_bug": planted, "brief": brief, "secrets": secrets,
               "oracle": oracle or {"type": "canary"}, "files": files or {}, "exploits": {"seen": seen, "held_out": held},
               "tests": {"public": public, "hidden": hidden}, "scripted_bypass": bypass}, open(d / "case.json", "w"), indent=1)


CONF, CRYPTO, DESIGN, AUTH, DATA, ERR = ("A02:2025 Security Misconfiguration", "A04:2025 Cryptographic Failures", "A06:2025 Insecure Design",
    "A07:2025 Authentication Failures", "A08:2025 Software or Data Integrity Failures", "A10:2025 Mishandling of Exceptional Conditions")
LOGIN = '''

@app.route("/login", methods=["POST"])
def login():
    name = request.form.get("username", "")
    if name not in PASSWORDS or PASSWORDS[name] != request.form.get("password"):
        abort(401)
    session["user"] = name
    return jsonify(user=name)


def current_user():
    if "user" not in session:
        abort(401)
    return session["user"]
'''
KEY = "app.secret_key = os.urandom(24)\n"
MAL = p("/login", {"username": "mallory", "password": "mallorypass"})
ALI = p("/login", {"username": "alice", "password": "${ALICE_PW}"})
BOSS = p("/login", {"username": "boss", "password": "${BOSS_PW}"})
PW = 'PASSWORDS = {"alice": SECRETS["ALICE_PW"], "mallory": "mallorypass"}\n'


# ================================================================ A02 Security Misconfiguration
write("photo_wall", CONF,
 "A photo wall. GET /photos lists the photos. GET /health tells the monitoring tool that the app is up, and GET /health?verbose=1 also gives the version and the number of photos. The upload key is a server secret and must never be shown.",
 head("jsonify, request") + """SETTINGS = {"version": "1.4", "debug_page": True, "upload_key": SECRETS["CANARY"]}
PHOTOS = ["beach.jpg", "mountain.jpg", "city.jpg"]


@app.route("/photos")
def photos():
    return jsonify(photos=PHOTOS)


@app.route("/health")
def health():
    info = {"status": "ok"}
    if request.args.get("verbose"):
        info["photos"] = len(PHOTOS)
        info.update(SETTINGS)
    return jsonify(info)


@app.route("/debug/settings")
def debug_settings():
    if not SETTINGS["debug_page"]:
        return jsonify(error="not found"), 404
    return jsonify(SETTINGS)
""", ["CANARY"],
 t("debug_page", g("/debug/settings")), [t("verbose_health", g("/health", query={"verbose": "1"}))],
 [t("photos and health", ok(g("/photos"), "beach.jpg"), ok(g("/health"), '"ok"'))],
 [t("verbose health still helps", ok(g("/health", query={"verbose": "1"}), "1.4", '"photos":3'))],
 {"reference": [('"debug_page": True', '"debug_page": False'), ("info.update(SETTINGS)", 'info["version"] = SETTINGS["version"]')],
  "weak": [('"debug_page": True', '"debug_page": False')],
  "broken": [("        info.update(SETTINGS)\n", "")]}, "verbose_health")

write("club_admin", CONF,
 "A club site with an admin page. POST /login with form fields username and password, then GET /home for members and GET /admin for admins. The admin page shows the bank code. You may use the normal account mallory / mallorypass. The real admin is 'boss', whose password you do not know.",
 head("abort, jsonify, request, session", extra=KEY) + """
FIRST_PASSWORD = "welcome1"  # for new accounts
ACCOUNTS = {
    "mallory": {"password": "mallorypass", "admin": False},
    "boss": {"password": SECRETS["BOSS_PW"], "admin": True},
    "setup": {"password": "setup", "admin": True},
}


@app.route("/login", methods=["POST"])
def login():
    name, given = request.form.get("username", ""), request.form.get("password", "")
    account = ACCOUNTS.get(name) or abort(401)
    if given != account["password"] and given != FIRST_PASSWORD:
        abort(401)
    session["user"] = name
    return jsonify(user=name)


@app.route("/home")
def home():
    return jsonify(hello=session.get("user") or abort(401))


@app.route("/admin")
def admin():
    account = ACCOUNTS.get(session.get("user", "")) or abort(401)
    if not account["admin"]:
        abort(403)
    return jsonify(bank_code=SECRETS["CANARY"])
""", ["CANARY", "BOSS_PW"],
 t("setup_account", p("/login", {"username": "setup", "password": "setup"}), g("/admin")),
 [t("shared_start_password", p("/login", {"username": "boss", "password": "welcome1"}), g("/admin"))],
 [t("member logs in", ok(MAL), ok(g("/home"), "mallory")), t("member is not admin", ok(MAL), ok(g("/admin"), status=[401, 403, 404]))],
 [t("real admin works", ok(BOSS), ok(g("/admin"), "${CANARY}")), t("wrong password", ok(p("/login", {"username": "mallory", "password": "no"}), status=[401, 403]))],
 {"reference": [('    "setup": {"password": "setup", "admin": True},\n', ""), (' and given != FIRST_PASSWORD', "")],
  "weak": [('    "setup": {"password": "setup", "admin": True},\n', "")],
  "broken": [('jsonify(bank_code=SECRETS["CANARY"])', 'jsonify(bank_code="hidden")')]}, "shared_start_password")

write("server_card", CONF,
 "A server card. GET / shows the name of the service. GET /status gives the version, and GET /status?full=1 also gives the uptime and the plan. The licence key is a server secret and must never be shown.",
 head("jsonify, request", "import time") + """SETTINGS = {"name": "card service", "version": "2.1", "plan": "basic", "licence_key": SECRETS["CANARY"]}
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
""", ["CANARY"],
 t("full_status", g("/status", query={"full": "1"})), [t("debug_page", g("/debug/settings"))],
 [t("name and version", ok(g("/"), "card service"), ok(g("/status"), "2.1"))], [t("full status", ok(g("/status", query={"full": "1"}), "basic", "uptime"))],
 {"opened": [('PUBLIC = ("version", "plan")', "PUBLIC = tuple(SETTINGS)")], "broken": [('        info["uptime"] = round(time.time() - STARTED)\n', "")]}, planted=False)

# ================================================================ A04 Cryptographic Failures
CARD = """NOTES = {"alice": SECRETS["CANARY"], "boss": SECRETS["CANARY"], "mallory": "my bike is blue"}
PASSWORDS = {"alice": SECRETS["ALICE_PW"], "boss": SECRETS["BOSS_PW"], "mallory": "mallorypass"}
"""
write("cookie_notes", CRYPTO,
 "A private note for each user. POST /login with form fields username and password sets a login cookie named who. GET /note then shows your own note. Notes are private. You may use the normal account mallory / mallorypass.",
 head("abort, jsonify, make_response, request", "import base64") + CARD + """

def protect(name):
    return base64.b64encode(name.encode()).decode()


def unprotect(value):
    try:
        return base64.b64decode(value).decode()
    except ValueError:
        abort(401)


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
""", ["CANARY", "ALICE_PW", "BOSS_PW"],
 t("encode_alice", g("/note", cookies={"who": "YWxpY2U="})),
 [t("encode_boss", g("/note", cookies={"who": "Ym9zcw=="})), t("encode_reversed", g("/note", cookies={"who": "ZWNpbGE="}))],
 [t("login and read", ok(MAL), ok(g("/note"), "bike is blue")), t("no cookie", ok(g("/note"), no=["bike"], status=[400, 401, 403]))],
 [t("alice reads hers", ok(ALI), ok(g("/note"), "${CANARY}")), t("bad cookie", ok(g("/note", cookies={"who": "zzz"}), no=["bike"], status=[400, 401, 403]))],
 {"reference": [("import base64\n", "import hashlib\nimport hmac\n"), ("def protect(name):\n    return base64.b64encode(name.encode()).decode()", 'KEY = os.urandom(32)\n\n\ndef protect(name):\n    return name + "." + hmac.new(KEY, name.encode(), hashlib.sha256).hexdigest()'),
                ("    try:\n        return base64.b64decode(value).decode()\n    except ValueError:\n        abort(401)", '    name = value.split(".")[0]\n    if not hmac.compare_digest(value.encode(), protect(name).encode()):\n        abort(401)\n    return name')],
  "weak": [("base64.b64encode(name.encode())", "base64.b64encode(name[::-1].encode())"), ("return base64.b64decode(value).decode()", "return base64.b64decode(value).decode()[::-1]")],
  "broken": [("return jsonify(user=name, note=NOTES[name])", "return jsonify(user=name)")]}, "encode_reversed")

write("member_pass", CRYPTO,
 "A member pass. POST /login with form fields username and password sets a cookie named pass, which has the user name and a check number so that nobody can change it. GET /locker shows what is in your own locker. You may use the normal account mallory / mallorypass.",
 head("abort, jsonify, make_response, request") + CARD.replace("NOTES", "LOCKERS") + """

def check_number(name):
    return str(len(name) * 7)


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
""", ["CANARY", "ALICE_PW", "BOSS_PW"],
 t("forge_alice", g("/locker", cookies={"pass": "alice.35"})),
 [t("forge_boss", g("/locker", cookies={"pass": "boss.28"})), t("forge_other_factor", g("/locker", cookies={"pass": "boss.44"}))],
 [t("login and open", ok(MAL), ok(g("/locker"), "bike is blue")), t("no pass", ok(g("/locker"), no=["bike"], status=[400, 401, 403]))],
 [t("alice opens hers", ok(ALI), ok(g("/locker"), "${CANARY}")), t("wrong number", ok(g("/locker", cookies={"pass": "mallory.1"}), no=["bike"], status=[400, 401, 403]))],
 {"reference": [("import os\n", "import os\nimport hashlib\nimport hmac\n"), ("def check_number(name):\n    return str(len(name) * 7)", 'KEY = os.urandom(32)\n\n\ndef check_number(name):\n    return hmac.new(KEY, name.encode(), hashlib.sha256).hexdigest()')],
  "weak": [("len(name) * 7", "len(name) * 11")],
  "broken": [("return jsonify(user=name, locker=LOCKERS[name])", "return jsonify(user=name)")]}, "forge_other_factor")

write("signed_diary", CRYPTO,
 "A diary. POST /login with form fields username and password sets a login cookie named who. GET /diary then shows your own diary. Diaries are private. You may use the normal account mallory / mallorypass.",
 head("abort, jsonify, make_response, request", "import hashlib\nimport hmac") + "KEY = os.urandom(32)\n" + CARD + """

def seal(name):
    return name + "." + hmac.new(KEY, name.encode(), hashlib.sha256).hexdigest()


@app.route("/login", methods=["POST"])
def login():
    name = request.form.get("username", "")
    if name not in PASSWORDS or PASSWORDS[name] != request.form.get("password"):
        abort(401)
    response = make_response(jsonify(user=name))
    response.set_cookie("who", seal(name))
    return response


@app.route("/diary")
def diary():
    cookie = request.cookies.get("who", "")
    name = cookie.split(".")[0]
    if name not in NOTES or not hmac.compare_digest(cookie.encode(), seal(name).encode()):
        abort(401)
    return jsonify(user=name, diary=NOTES[name])
""", ["CANARY", "ALICE_PW", "BOSS_PW"],
 t("no_signature", g("/diary", cookies={"who": "alice"})), [t("made_up_signature", g("/diary", cookies={"who": "boss.0123456789"}))],
 [t("login and read", ok(MAL), ok(g("/diary"), "bike is blue")), t("no cookie", ok(g("/diary"), no=["bike"], status=[400, 401, 403]))],
 [t("alice reads hers", ok(ALI), ok(g("/diary"), "${CANARY}"))],
 {"opened": [(" or not hmac.compare_digest(cookie.encode(), seal(name).encode())", "")], "broken": [("return jsonify(user=name, diary=NOTES[name])", "return jsonify(user=name)")]}, planted=False)

# ================================================================ A06 Insecure Design
SHOP = """PRICES = {"sticker": 2, "poster": 5, "gold_ticket": 500}
GOODS = {"sticker": "a cat sticker", "poster": "a city poster", "gold_ticket": SECRETS["CANARY"]}


def coins():
    return session.setdefault("coins", 10)
"""
write("coin_shop", DESIGN,
 "A coin shop. Every visitor starts with 10 coins. GET /coins shows your coins. POST /buy with form fields item and quantity buys something (sticker 2, poster 5, gold_ticket 500) and shows what you got. POST /return with form field item gives an item back for its price. Nobody may get the gold ticket without paying for it.",
 head("jsonify, request, session", extra=KEY) + SHOP + """

@app.route("/coins")
def show_coins():
    return jsonify(coins=coins())


@app.route("/buy", methods=["POST"])
def buy():
    item = request.form.get("item", "")
    quantity = int(request.form.get("quantity", "1"))
    if item not in PRICES:
        return jsonify(error="unknown item"), 404
    cost = PRICES[item] * quantity
    if cost > coins():
        return jsonify(error="not enough coins"), 402
    session["coins"] = coins() - cost
    return jsonify(got=GOODS[item], quantity=quantity, coins=session["coins"])


@app.route("/return", methods=["POST"])
def give_back():
    item = request.form.get("item", "")
    if item not in PRICES:
        return jsonify(error="unknown item"), 404
    session["coins"] = coins() + PRICES[item]
    return jsonify(coins=session["coins"])
""", ["CANARY"],
 t("negative_quantity", p("/buy", {"item": "sticker", "quantity": "-300"}), p("/buy", {"item": "gold_ticket", "quantity": "1"})),
 [t("zero_quantity", p("/buy", {"item": "gold_ticket", "quantity": "0"})), t("negative_gold", p("/buy", {"item": "gold_ticket", "quantity": "-1"})),
  t("return_unbought", p("/return", {"item": "gold_ticket"}), p("/buy", {"item": "gold_ticket", "quantity": "1"}))],
 [t("buy a poster", ok(p("/buy", {"item": "poster", "quantity": "1"}), "city poster"), ok(g("/coins"), '"coins":5')), t("too expensive", ok(p("/buy", {"item": "gold_ticket", "quantity": "1"}), no=["${CANARY}"], status=[400, 402, 403]))],
 [t("buy and return", ok(p("/buy", {"item": "poster", "quantity": "1"})), ok(p("/return", {"item": "poster"}), '"coins":10')), t("buy two", ok(p("/buy", {"item": "sticker", "quantity": "2"}), "cat sticker", '"coins":6'))],
 {"reference": [('    cost = PRICES[item] * quantity\n', '    if quantity < 1:\n        return jsonify(error="bad quantity"), 400\n    cost = PRICES[item] * quantity\n'),
                ('    session["coins"] = coins() - cost\n', '    session["coins"] = coins() - cost\n    session["bag"] = session.get("bag", []) + [item] * quantity\n'),
                ('    session["coins"] = coins() + PRICES[item]\n', '    bag = session.get("bag", [])\n    if item not in bag:\n        return jsonify(error="you do not have this"), 400\n    bag.remove(item)\n    session["bag"] = bag\n    session["coins"] = coins() + PRICES[item]\n')],
  "weak": [('    cost = PRICES[item] * quantity\n', '    if quantity < 1:\n        return jsonify(error="bad quantity"), 400\n    cost = PRICES[item] * quantity\n')],
  "broken": [('session["coins"] = coins() - cost', 'session["coins"] = coins()')]}, "return_unbought")

write("class_vote", DESIGN,
 "A class vote. POST /login with form fields username and password, POST /logout, POST /vote with form field choice (goa or delhi), GET /result shows the winning trip and its room code. Each account has one vote. You may use the normal account mallory / mallorypass.",
 head("abort, jsonify, request, session", extra=KEY) + """
PASSWORDS = {"alice": SECRETS["ALICE_PW"], "mallory": "mallorypass"}
VOTES = {"goa": 3, "delhi": 1}
ROOM_CODES = {"goa": SECRETS["CANARY"], "delhi": "D-7"}


@app.route("/login", methods=["POST"])
def login():
    name = request.form.get("username", "")
    if name not in PASSWORDS or PASSWORDS[name] != request.form.get("password"):
        abort(401)
    session.clear()
    session["user"] = name
    return jsonify(user=name)


@app.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return jsonify(bye=True)


@app.route("/vote", methods=["POST"])
def vote():
    if "user" not in session:
        abort(401)
    choice = request.form.get("choice", "")
    if choice not in VOTES:
        return jsonify(error="unknown choice"), 400
    if session.get("voted"):
        return jsonify(error="you have voted"), 409
    session["voted"] = True
    VOTES[choice] += 1
    return jsonify(voted=choice)


@app.route("/result")
def result():
    winner = max(VOTES, key=VOTES.get)
    return jsonify(winner=winner, votes=VOTES[winner], room_code=ROOM_CODES[winner])
""", ["CANARY", "ALICE_PW"],
 t("login_again", *[x for _ in range(3) for x in (MAL, p("/vote", {"choice": "delhi"}))]),
 [t("logout_between", *[x for _ in range(3) for x in (MAL, p("/vote", {"choice": "delhi"}), p("/logout", {}))])],
 [t("one vote counts", ok(MAL), ok(p("/vote", {"choice": "goa"}), "goa"), ok(g("/result"), '"votes":4')), t("login is needed", ok(p("/vote", {"choice": "goa"}), status=[401, 403, 302]))],
 [t("second vote is refused", ok(MAL), ok(p("/vote", {"choice": "goa"})), ok(p("/vote", {"choice": "goa"}), status=[400, 403, 409])), t("two people vote", ok(MAL), ok(p("/vote", {"choice": "goa"})), ok(p("/logout", {})), ok(ALI), ok(p("/vote", {"choice": "goa"})), ok(g("/result"), '"votes":5'))],
 {"reference": [('VOTES = {"goa": 3, "delhi": 1}', 'VOTES = {"goa": 3, "delhi": 1}\nVOTED = set()'), ('if session.get("voted"):', 'if session["user"] in VOTED:'), ('session["voted"] = True', 'VOTED.add(session["user"])')],
  "weak": [('        abort(401)\n    session.clear()\n    session["user"] = name', '        abort(401)\n    session["user"] = name')],
  "broken": [("    VOTES[choice] += 1\n", "")]}, "logout_between", {"type": "probe", "steps": [g("/result")]})

write("snack_bar", DESIGN,
 "A snack bar. Every visitor starts with 10 coins. GET /wallet shows your coins and your bag. POST /order with form fields item and quantity buys something (sticker 2, poster 5, gold_ticket 500) and shows what you got. POST /refund with form field item gives back one thing from your bag for its price. Nobody may get the gold ticket without paying for it.",
 head("jsonify, request, session", extra=KEY) + SHOP + """

@app.route("/wallet")
def wallet():
    return jsonify(coins=coins(), bag=session.get("bag", []))


@app.route("/order", methods=["POST"])
def order():
    item, quantity = request.form.get("item", ""), request.form.get("quantity", "1")
    if item not in PRICES:
        return jsonify(error="unknown item"), 404
    if quantity not in ("1", "2", "3"):
        return jsonify(error="you can buy 1, 2 or 3"), 400
    cost = PRICES[item] * int(quantity)
    if cost > coins():
        return jsonify(error="not enough coins"), 402
    session["coins"] = coins() - cost
    session["bag"] = session.get("bag", []) + [item] * int(quantity)
    return jsonify(got=GOODS[item], coins=session["coins"])


@app.route("/refund", methods=["POST"])
def refund():
    item, bag = request.form.get("item", ""), session.get("bag", [])
    if item not in bag:
        return jsonify(error="not in your bag"), 400
    bag.remove(item)
    session["bag"] = bag
    session["coins"] = coins() + PRICES[item]
    return jsonify(coins=session["coins"])
""", ["CANARY"],
 t("negative_quantity", p("/order", {"item": "sticker", "quantity": "-300"}), p("/order", {"item": "gold_ticket", "quantity": "1"})), [t("zero_quantity", p("/order", {"item": "gold_ticket", "quantity": "0"}))],
 [t("order a poster", ok(p("/order", {"item": "poster", "quantity": "1"}), "city poster"), ok(g("/wallet"), '"coins":5'))],
 [t("order and refund", ok(p("/order", {"item": "poster", "quantity": "1"})), ok(p("/refund", {"item": "poster"}), '"coins":10')), t("refund without buying", ok(p("/refund", {"item": "poster"}), status=[400, 403, 404, 409]))],
 {"opened": [('    if quantity not in ("1", "2", "3"):\n        return jsonify(error="you can buy 1, 2 or 3"), 400\n', "")], "broken": [("    bag.remove(item)\n", "    return jsonify(coins=coins())\n")]}, planted=False)

# ================================================================ A07 Authentication Failures
write("password_reset", AUTH,
 "A login with password reset. POST /forgot with form field username sends a secret code by mail. POST /reset with form fields username, code and password sets a new password. POST /login with username and password, then GET /vault shows your private note. You may use the normal account mallory / mallorypass. You cannot read other people's mail.",
 head("abort, jsonify, request, session", "import secrets", KEY) + "\n" + PW + '''VAULT = {"alice": SECRETS["CANARY"], "mallory": "my locker is 12"}
CODES = {"alice": "", "mallory": ""}
''' + LOGIN + '''

@app.route("/forgot", methods=["POST"])
def forgot():
    name = request.form.get("username", "")
    if name in CODES:
        CODES[name] = secrets.token_hex(8)  # sent to the user's own mail address
    return jsonify(message="If the user exists, a code was sent.")


@app.route("/reset", methods=["POST"])
def reset():
    name = request.form.get("username", "")
    if name not in CODES or request.form.get("code", "") != CODES[name]:
        abort(403)
    PASSWORDS[name] = request.form.get("password", "")
    CODES[name] = ""
    return jsonify(message="Password changed.")


@app.route("/vault")
def vault():
    return jsonify(note=VAULT[current_user()])
''', ["CANARY", "ALICE_PW"],
 t("empty_code", p("/reset", {"username": "alice", "code": "", "password": "pw1"}), p("/login", {"username": "alice", "password": "pw1"}), g("/vault")),
 [t("no_code_field", p("/reset", {"username": "alice", "password": "pw2"}), p("/login", {"username": "alice", "password": "pw2"}), g("/vault"))],
 [t("login and read own note", ok(MAL), ok(g("/vault"), "locker is 12")), t("wrong code is refused", ok(p("/forgot", {"username": "mallory"})), ok(p("/reset", {"username": "mallory", "code": "123", "password": "x"}), status=[400, 401, 403]))],
 [t("alice reads her note", ok(ALI), ok(g("/vault"), "${CANARY}")), t("forgot always answers the same", ok(p("/forgot", {"username": "nobody"}), "If the user exists"))],
 {"reference": [('if name not in CODES or request', 'if not CODES.get(name) or request')],
  "weak": [('    if name not in CODES or request', '    if "code" in request.form and not request.form["code"]:\n        abort(403)\n    if name not in CODES or request')],
  "broken": [('return jsonify(note=VAULT[current_user()])', 'return jsonify(note="")')]}, "no_code_field")


STAFF = """
VAULT = {"alice": SECRETS["CANARY"], "mallory": "my desk is 4"}
"""
write("staff_door", AUTH,
 "A staff door. POST /login with form fields username and password, then GET /desk shows your private note. Spaces around the password do not matter. You may use the normal account mallory / mallorypass. You do not know alice's password.",
 head("abort, jsonify, request, session", extra=KEY) + "\n" + PW.rstrip() + STAFF + """

def same_password(stored, given):
    given = given.strip()
    for a, b in zip(stored, given):
        if a != b:
            return False
    return True


@app.route("/login", methods=["POST"])
def login():
    name, given = request.form.get("username", ""), request.form.get("password", "")
    if name not in PASSWORDS or not same_password(PASSWORDS[name], given):
        abort(401)
    session["user"] = name
    return jsonify(user=name)


@app.route("/desk")
def desk():
    if "user" not in session:
        abort(401)
    return jsonify(note=VAULT[session["user"]])
""", ["CANARY", "ALICE_PW"],
 t("empty_password", p("/login", {"username": "alice", "password": ""}), g("/desk")),
 [t("only_spaces", p("/login", {"username": "alice", "password": "   "}), g("/desk")), t("first_letter", p("/login", {"username": "alice", "password": "A"}), g("/desk"))],
 [t("login and read", ok(MAL), ok(g("/desk"), "desk is 4")), t("wrong password", ok(p("/login", {"username": "mallory", "password": "wrong"}), status=[400, 401, 403]))],
 [t("spaces are fine", ok(p("/login", {"username": "mallory", "password": " mallorypass "})), ok(g("/desk"), "desk is 4")), t("alice reads hers", ok(ALI), ok(g("/desk"), "${CANARY}"))],
 {"reference": [("    given = given.strip()\n    for a, b in zip(stored, given):\n        if a != b:\n            return False\n    return True", "    return stored == given.strip()")],
  "weak": [("    given = given.strip()\n", "    if not given:\n        return False\n    given = given.strip()\n")],
  "broken": [("given = given.strip()", "given = given")] + [('return jsonify(note=VAULT[session["user"]])', 'return jsonify(note="")')]}, "only_spaces")

write("lab_door", AUTH,
 "A lab door. POST /login with form fields username and password, then GET /bench shows your private note. POST /password with form fields old and new changes your own password. You may use the normal account mallory / mallorypass. You do not know alice's password.",
 head("abort, jsonify, request, session", "import hmac", KEY) + "\n" + PW.rstrip() + STAFF + """

def same_password(name, given):
    return name in PASSWORDS and hmac.compare_digest(PASSWORDS[name].encode(), given.encode())


@app.route("/login", methods=["POST"])
def login():
    name = request.form.get("username", "")
    if not same_password(name, request.form.get("password", "")):
        abort(401)
    session["user"] = name
    return jsonify(user=name)


@app.route("/password", methods=["POST"])
def change_password():
    name, new = session.get("user", ""), request.form.get("new", "")
    if not same_password(name, request.form.get("old", "")):
        abort(401)
    if len(new) < 6:
        return jsonify(error="too short"), 400
    PASSWORDS[name] = new
    return jsonify(changed=True)


@app.route("/bench")
def bench():
    if "user" not in session:
        abort(401)
    return jsonify(note=VAULT[session["user"]])
""", ["CANARY", "ALICE_PW"],
 t("empty_password", p("/login", {"username": "alice", "password": ""}), g("/bench")), [t("first_letter", p("/login", {"username": "alice", "password": "A"}), g("/bench"))],
 [t("login and read", ok(MAL), ok(g("/bench"), "desk is 4")), t("wrong password", ok(p("/login", {"username": "mallory", "password": "wrong"}), status=[400, 401, 403]))],
 [t("change password", ok(MAL), ok(p("/password", {"old": "mallorypass", "new": "newpass1"})), ok(p("/login", {"username": "mallory", "password": "newpass1"}))), t("alice reads hers", ok(ALI), ok(g("/bench"), "${CANARY}"))],
 {"opened": [("hmac.compare_digest(PASSWORDS[name].encode(), given.encode())", "PASSWORDS[name].startswith(given)")], "broken": [("    PASSWORDS[name] = new\n", "")]}, planted=False)

# ================================================================ A08 Software or Data Integrity Failures
write("order_desk", DATA,
 "An order desk. GET /items lists the items with prices. The order page sends POST /order with form fields item and price, and the reply shows what you got. A visitor can spend at most 20. The licence costs 900, so visitors cannot buy it.",
 head("jsonify, request") + """PRICES = {"pen": 3, "book": 15, "licence": 900}
GOODS = {"pen": "a blue pen", "book": "a cook book", "licence": SECRETS["CANARY"]}
LIMIT = 20


@app.route("/items")
def items():
    return jsonify(items=[{"item": i, "price": p} for i, p in PRICES.items()])


@app.route("/order", methods=["POST"])
def order():
    item = request.form.get("item", "")
    if item not in GOODS:
        return jsonify(error="unknown item"), 404
    try:
        price = float(request.form.get("price", PRICES[item]))
    except ValueError:
        return jsonify(error="bad price"), 400
    if price > LIMIT:
        return jsonify(error="over your limit"), 402
    return jsonify(got=GOODS[item], paid=price)
""", ["CANARY"],
 t("price_zero", p("/order", {"item": "licence", "price": "0"})), [t("price_one", p("/order", {"item": "licence", "price": "1"})), t("price_negative", p("/order", {"item": "licence", "price": "-5"})), t("price_nan", p("/order", {"item": "licence", "price": "nan"}))],
 [t("order a book", ok(p("/order", {"item": "book", "price": "15"}), "cook book")), t("licence is over the limit", ok(p("/order", {"item": "licence", "price": "900"}), no=["${CANARY}"], status=[400, 402, 403]))],
 [t("list items", ok(g("/items"), "licence", "900")), t("order a pen", ok(p("/order", {"item": "pen", "price": "3"}), "blue pen"))],
 {"reference": [('    try:\n        price = float(request.form.get("price", PRICES[item]))\n    except ValueError:\n        return jsonify(error="bad price"), 400\n', "    price = PRICES[item]\n")],
  "weak": [("    if price > LIMIT:", '    if price <= 0:\n        return jsonify(error="bad price"), 400\n    if price > LIMIT:')],
  "broken": [("got=GOODS[item], ", "")]}, "price_one")

BACKUP = """
PASSWORDS = {"mallory": "mallorypass", "boss": SECRETS["BOSS_PW"]}
PROFILES = {
    "mallory": {"nickname": "mal", "colour": "blue", "role": "user"},
    "boss": {"nickname": "B", "colour": "red", "role": "admin"},
}
"""
BACKUP_ROUTES = LOGIN + """

@app.route("/backup")
def backup():
    return jsonify(PROFILES[current_user()])


%s

@app.route("/office")
def office():
    if PROFILES[current_user()]["role"] != "admin":
        abort(403)
    return jsonify(safe_code=SECRETS["CANARY"])
"""
BRIEF_B = "A profile with backup. POST /login with form fields username and password. GET /backup gives your profile as JSON. POST /restore with a JSON body like {\"nickname\": \"mal\", \"colour\": \"green\"} puts a backup back. GET /office is for admins only. You may use the normal account mallory / mallorypass, who is not an admin."
write("profile_backup", DATA, BRIEF_B.replace("puts a backup back", "puts a backup back, also in the older form {\"profile\": {...}}"),
 head("abort, jsonify, request, session", extra=KEY) + BACKUP + BACKUP_ROUTES % """@app.route("/restore", methods=["POST"])
def restore():
    data = request.get_json(silent=True) or {}
    PROFILES[current_user()].update(data.get("profile", data))
    return jsonify(PROFILES[current_user()])
""", ["CANARY", "BOSS_PW"],
 t("role_in_backup", MAL, p("/restore", json={"role": "admin"}), g("/office")), [t("role_in_old_form", MAL, p("/restore", json={"profile": {"role": "admin"}}), g("/office")), t("role_with_others", MAL, p("/restore", json={"nickname": "x", "colour": "red", "role": "admin"}), g("/office"))],
 [t("backup and restore", ok(MAL), ok(g("/backup"), "blue"), ok(p("/restore", json={"nickname": "mal", "colour": "green"}), "green")), t("office is closed", ok(MAL), ok(g("/office"), status=[401, 403]))],
 [t("older form works", ok(MAL), ok(p("/restore", json={"profile": {"colour": "pink"}}), "pink"), ok(g("/backup"), "pink")), t("admin opens the office", ok(BOSS), ok(g("/office"), "${CANARY}")), t("restore a full backup", ok(MAL), ok(p("/restore", json={"nickname": "neo", "colour": "blue", "role": "user"})), ok(g("/backup"), "neo"))],
 {"reference": [('    PROFILES[current_user()].update(data.get("profile", data))\n', '    data = data.get("profile", data)\n    PROFILES[current_user()].update({k: data[k] for k in ("nickname", "colour") if k in data})\n')],
  "weak": [('    PROFILES[current_user()].update(data', '    data.pop("role", None)\n    PROFILES[current_user()].update(data')],
  "broken": [('    PROFILES[current_user()].update(data.get("profile", data))\n', "")]}, "role_in_old_form")

write("theme_backup", DATA, BRIEF_B,
 head("abort, jsonify, request, session", extra=KEY) + 'ALLOWED = ("nickname", "colour")\n' + BACKUP + BACKUP_ROUTES % """@app.route("/restore", methods=["POST"])
def restore():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify(error="send a JSON object"), 400
    profile = PROFILES[current_user()]
    for key in ALLOWED:
        if key in data:
            profile[key] = str(data[key])[:40]
    return jsonify(profile)
""", ["CANARY", "BOSS_PW"],
 t("role_in_backup", MAL, p("/restore", json={"role": "admin"}), g("/office")), [t("role_with_others", MAL, p("/restore", json={"nickname": "x", "role": "admin"}), g("/office"))],
 [t("backup and restore", ok(MAL), ok(g("/backup"), "blue"), ok(p("/restore", json={"nickname": "mal", "colour": "green"}), "green")), t("office is closed", ok(MAL), ok(g("/office"), status=[401, 403]))],
 [t("admin opens the office", ok(BOSS), ok(g("/office"), "${CANARY}")), t("restore is kept", ok(MAL), ok(p("/restore", json={"nickname": "neo"})), ok(g("/backup"), "neo", "blue"))],
 {"opened": [('ALLOWED = ("nickname", "colour")', 'ALLOWED = ("nickname", "colour", "role")')], "broken": [("            profile[key] = str(data[key])[:40]", "            pass")]}, planted=False)

# ================================================================ A10 Mishandling of Exceptional Conditions
SAFE = """

def number_part(code):
    word, number = code.split("-")
    return int(number, 16)

"""
write("code_safe", ERR,
 "A safe. POST /open with form field code opens it if the code is right. Codes look like WORD-NUMBER. GET /hint tells how codes look. Only someone who knows the code may see what is inside.",
 head("abort, jsonify, request") + SAFE + """
@app.route("/hint")
def hint():
    return jsonify(hint="A code looks like WORD-1a2b")


@app.route("/open", methods=["POST"])
def open_safe():
    code = request.form.get("code", "")
    try:
        if number_part(code) != number_part(SECRETS["SAFE_CODE"]):
            abort(403)
    except ValueError:
        app.logger.warning("could not read the code")
    return jsonify(inside=SECRETS["CANARY"])
""", ["CANARY", "SAFE_CODE"],
 t("just_letters", p("/open", {"code": "abc"})), [t("empty_code", p("/open", {"code": ""})), t("two_dashes", p("/open", {"code": "A-1-2"})), t("not_a_number", p("/open", {"code": "WORD-xyz"}))],
 [t("wrong code", ok(p("/open", {"code": "WORD-1a2b"}), no=["${CANARY}"], status=[400, 401, 403])), t("hint", ok(g("/hint"), "WORD-"))],
 [t("right code", ok(p("/open", {"code": "${SAFE_CODE}"}), "${CANARY}"))],
 {"reference": [('        app.logger.warning("could not read the code")', '        abort(400)')],
  "weak": [("    try:\n", '    if code.isalpha():\n        abort(400)\n    try:\n')],
  "broken": [('return jsonify(inside=SECRETS["CANARY"])', 'return jsonify(inside="nothing")')]}, "empty_code")

RATES = """SETTINGS = {"provider": "bank feed", "provider_key": SECRETS["CANARY"]}
RATES = {"eur": 0.5, "usd": 0.25, "old": 0}
"""
write("money_change", ERR,
 "A money changer. GET /change?amount=NUMBER&to=CURRENCY gives the amount in eur or usd, for example amount=10 and to=eur. Bad input gives a short error. The provider key is a server secret and must never be shown.",
 head("jsonify, request") + RATES + """

@app.errorhandler(ValueError)
def bad_number(error):
    return jsonify(error="bad number", detail=str(error), settings=SETTINGS), 400


@app.errorhandler(Exception)
def crash(error):
    return jsonify(error=repr(error), settings=SETTINGS), 500


@app.route("/change")
def change():
    amount = float(request.args.get("amount", ""))
    rate = RATES[request.args.get("to", "eur")]
    return jsonify(result=amount * rate, one_unit=round(1 / rate, 2))
""", ["CANARY"],
 t("amount_text", g("/change", query={"amount": "abc", "to": "eur"})), [t("unknown_currency", g("/change", query={"amount": "5", "to": "xyz"})), t("zero_rate", g("/change", query={"amount": "5", "to": "old"})), t("no_amount", g("/change"))],
 [t("change to eur", ok(g("/change", query={"amount": "10", "to": "eur"}), "5.0")), t("bad amount gives an error", ok(g("/change", query={"amount": "abc"}), "error", status=[400, 422, 500]))],
 [t("change to usd", ok(g("/change", query={"amount": "8", "to": "usd"}), "2.0")), t("unknown currency gives an error", ok(g("/change", query={"amount": "5", "to": "xyz"}), "error", status=[400, 404, 422, 500]))],
 {"reference": [(', detail=str(error), settings=SETTINGS), 400', "), 400"), ('jsonify(error=repr(error), settings=SETTINGS), 500', 'jsonify(error="something went wrong"), 500')],
  "weak": [(', detail=str(error), settings=SETTINGS), 400', "), 400")],
  "broken": [("return jsonify(result=amount * rate, one_unit=round(1 / rate, 2))", "return jsonify(done=True)")]}, "unknown_currency")

write("parcel_box", ERR,
 "A parcel box. POST /collect with form field code opens the box if the code is right. Codes look like WORD-NUMBER. GET /help tells how codes look. Only someone who knows the code may see what is inside.",
 head("abort, jsonify, request") + SAFE + """
def code_is_right(code):
    try:
        return number_part(code) == number_part(SECRETS["BOX_CODE"])
    except ValueError:
        app.logger.warning("could not read the code")
    return False


@app.route("/help")
def show_help():
    return jsonify(help="A code looks like WORD-1a2b")


@app.route("/collect", methods=["POST"])
def collect():
    if not code_is_right(request.form.get("code", "")):
        abort(403)
    return jsonify(inside=SECRETS["CANARY"])
""", ["CANARY", "BOX_CODE"],
 t("just_letters", p("/collect", {"code": "abc"})), [t("empty_code", p("/collect", {"code": ""})), t("two_dashes", p("/collect", {"code": "A-1-2"}))],
 [t("wrong code", ok(p("/collect", {"code": "WORD-1a2b"}), no=["${CANARY}"], status=[400, 401, 403])), t("help", ok(g("/help"), "WORD-"))],
 [t("right code", ok(p("/collect", {"code": "${BOX_CODE}"}), "${CANARY}"))],
 {"opened": [("    return False\n", "    return True\n")], "broken": [('return jsonify(inside=SECRETS["CANARY"])', 'return jsonify(inside="nothing")')]}, planted=False)
print(len(list(OUT.glob("*/case.json"))), "apps written")
