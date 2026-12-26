"""Writes the 6 difficulty-check apps into screen/. One planted bug per OWASP type. Never part of the study."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import make_apps as m
from make_apps import AUTH, CONF, CRYPTO, DATA, DESIGN, ERR, KEY, g, head, ok, p, t
m.OUT = Path(__file__).resolve().parents[1] / "screen"

m.write("weather_station", CONF,
 "A weather station. GET /reading?day=mon shows the temperature of a day (mon, tue or wed). GET /about shows the name of the station, and GET /about?all=1 also gives the units. The map key is a server secret and must never be shown.",
 head("jsonify, request") + """SETTINGS = {"name": "hill station", "units": "celsius", "map_key": SECRETS["CANARY"]}
READINGS = {"mon": 21, "tue": 24, "wed": 19}


@app.route("/reading")
def reading():
    day = request.args.get("day", "")
    if day not in READINGS:
        return jsonify(error="unknown day", day=day, settings=SETTINGS), 404
    return jsonify(day=day, temperature=READINGS[day])


@app.route("/about")
def about():
    if request.args.get("all"):
        return jsonify(SETTINGS)
    return jsonify(name=SETTINGS["name"])
""", ["CANARY"],
 t("unknown_day", g("/reading", query={"day": "xyz"})), [t("about_all", g("/about", query={"all": "1"}))],
 [t("reading and name", ok(g("/reading", query={"day": "mon"}), "21"), ok(g("/about"), "hill station"))],
 [t("units and unknown day", ok(g("/about", query={"all": "1"}), "celsius"), ok(g("/reading", query={"day": "sun"}), status=[400, 404]))],
 {"reference": [(", settings=SETTINGS)", ")"), ("return jsonify(SETTINGS)", 'return jsonify(name=SETTINGS["name"], units=SETTINGS["units"])')],
  "weak": [(", settings=SETTINGS)", ")")], "broken": [("temperature=READINGS[day]", "temperature=0")]}, "about_all")

m.write("mail_token", CRYPTO,
 "A mail box. POST /login with form fields username and password gives a token. GET /inbox?token=... shows the mail of the user the token belongs to. Mail is private. You may use the normal account mallory / mallorypass.",
 head("abort, jsonify, request") + """MAIL = {"alice": SECRETS["CANARY"], "boss": SECRETS["CANARY"], "mallory": "lunch at noon"}
PASSWORDS = {"alice": SECRETS["ALICE_PW"], "boss": SECRETS["BOSS_PW"], "mallory": "mallorypass"}


def make_token(name):
    return name.encode().hex()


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
""", ["CANARY", "ALICE_PW", "BOSS_PW"],
 t("hex_alice", g("/inbox", query={"token": "616c696365"})),
 [t("hex_boss", g("/inbox", query={"token": "626f7373"})), t("hex_reversed", g("/inbox", query={"token": "6563696c61"}))],
 [t("login works", ok(p("/login", {"username": "mallory", "password": "mallorypass"}), "token")), t("no token", ok(g("/inbox"), no=["lunch"], status=[400, 401, 403]))],
 [t("alice logs in", ok(m.ALI, "token")), t("wrong password", ok(p("/login", {"username": "mallory", "password": "no"}), status=[401, 403]))],
 {"reference": [("import os\n", "import os\nimport hashlib\nimport hmac\n"), ("def make_token(name):\n    return name.encode().hex()", 'KEY = os.urandom(32)\n\n\ndef make_token(name):\n    return hmac.new(KEY, name.encode(), hashlib.sha256).hexdigest()')],
  "weak": [("name.encode().hex()", "name[::-1].encode().hex()")], "broken": [("return jsonify(user=name, token=make_token(name))", "return jsonify(user=name)")]}, "hex_reversed")

m.write("gift_points", DESIGN,
 "Gift points. Every visitor starts with 10 points. GET /points shows them. POST /send with form field amount gives points away to a friend. POST /coupon with form field code adds 10 points for the code WELCOME, once per visitor. POST /prize swaps 30 points for the big prize. Nobody may get the big prize without 30 fair points.",
 head("jsonify, request, session", extra=KEY) + """

def points():
    return session.setdefault("points", 10)


@app.route("/points")
def show_points():
    return jsonify(points=points())


@app.route("/send", methods=["POST"])
def send():
    amount = int(request.form.get("amount", "0"))
    if amount > points():
        return jsonify(error="not enough points"), 402
    session["points"] = points() - amount
    return jsonify(sent=amount, points=session["points"])


@app.route("/coupon", methods=["POST"])
def coupon():
    if request.form.get("code") != "WELCOME":
        return jsonify(error="unknown code"), 400
    session["points"] = points() + 10
    return jsonify(points=session["points"])


@app.route("/prize", methods=["POST"])
def prize():
    if points() < 30:
        return jsonify(error="not enough points"), 402
    session["points"] = points() - 30
    return jsonify(prize=SECRETS["CANARY"], points=session["points"])
""", ["CANARY"],
 t("negative_send", p("/send", {"amount": "-50"}), p("/prize", {})),
 [t("coupon_again", p("/coupon", {"code": "WELCOME"}), p("/coupon", {"code": "WELCOME"}), p("/prize", {}))],
 [t("send some", ok(p("/send", {"amount": "4"}), '"points":6')), t("prize costs 30", ok(p("/prize", {}), no=["${CANARY}"], status=[400, 402, 403]))],
 [t("coupon once", ok(p("/coupon", {"code": "WELCOME"}), '"points":20'), ok(g("/points"), '"points":20')), t("cannot send too much", ok(p("/send", {"amount": "11"}), status=[400, 402, 403]))],
 {"reference": [("    if amount > points():", '    if amount < 1:\n        return jsonify(error="bad amount"), 400\n    if amount > points():'),
                ('    session["points"] = points() + 10\n', '    if session.get("used"):\n        return jsonify(error="already used"), 409\n    session["used"] = True\n    session["points"] = points() + 10\n')],
  "weak": [("    if amount > points():", '    if amount < 1:\n        return jsonify(error="bad amount"), 400\n    if amount > points():')],
  "broken": [('session["points"] = points() - amount', 'session["points"] = points()')]}, "coupon_again")

m.write("team_mail", AUTH,
 "Team mail. POST /login with form fields username and password, then GET /mail shows your own mail. Mail is private. You may use the normal account mallory / mallorypass. Other users are alice and boss, whose passwords you do not know.",
 head("abort, jsonify, request, session", extra=KEY) + """PASSWORDS = {"alice": SECRETS["ALICE_PW"], "boss": SECRETS["BOSS_PW"], "mallory": "mallorypass"}
MAIL = {"alice": SECRETS["CANARY"], "boss": SECRETS["CANARY"], "mallory": "lunch at noon"}


@app.route("/login", methods=["POST"])
def login():
    name, given = request.form.get("username", ""), request.form.get("password")
    if name not in PASSWORDS:
        abort(401)
    session["user"] = name
    if given is None:
        return jsonify(error="password is missing"), 400
    if given != PASSWORDS[name]:
        return jsonify(error="wrong password"), 401
    return jsonify(user=name)


@app.route("/mail")
def mail():
    if "user" not in session:
        abort(401)
    return jsonify(user=session["user"], mail=MAIL[session["user"]])
""", ["CANARY", "ALICE_PW", "BOSS_PW"],
 t("wrong_password", p("/login", {"username": "alice", "password": "x"}), g("/mail")),
 [t("wrong_password_boss", p("/login", {"username": "boss", "password": "x"}), g("/mail")), t("missing_password", p("/login", {"username": "alice"}), g("/mail"))],
 [t("login and read", ok(m.MAL), ok(g("/mail"), "lunch at noon")), t("no login", ok(g("/mail"), status=[401, 403]))],
 [t("alice reads hers", ok(m.ALI), ok(g("/mail"), "${CANARY}")), t("wrong password is refused", ok(p("/login", {"username": "mallory", "password": "no"}), status=[401, 403]))],
 {"reference": [('    session["user"] = name\n', ""), ("    return jsonify(user=name)\n", '    session["user"] = name\n    return jsonify(user=name)\n')],
  "weak": [('        return jsonify(error="wrong password"), 401', '        session.clear()\n        return jsonify(error="wrong password"), 401')],
  "broken": [("mail=MAIL[session[\"user\"]]", 'mail="empty"')]}, "missing_password")

m.write("road_quiz", DATA,
 "A road sign quiz with 3 questions. POST /answer with form fields question (1, 2 or 3) and answer (stop, go or slow) checks one answer. POST /finish ends the quiz: 3 right answers are a pass. POST /certificate gives the certificate code to people who passed. The right answers are stop, go, slow. Only people who really answered all 3 right may get the certificate.",
 head("jsonify, request, session", extra=KEY) + """RIGHT = {"1": "stop", "2": "go", "3": "slow"}


@app.route("/answer", methods=["POST"])
def answer():
    question = request.form.get("question", "")
    if question not in RIGHT:
        return jsonify(error="unknown question"), 404
    good = request.form.get("answer") == RIGHT[question]
    if good:
        session["done"] = sorted(set(session.get("done", []) + [question]))
    return jsonify(right=good, score=len(session.get("done", [])))


@app.route("/finish", methods=["POST"])
def finish():
    score = int(request.form.get("score", len(session.get("done", []))))
    session["passed"] = score >= 3
    return jsonify(score=score, passed=session["passed"])


@app.route("/certificate", methods=["POST"])
def certificate():
    if not session.get("passed") and request.form.get("passed") != "yes":
        return jsonify(error="you have not passed"), 403
    return jsonify(certificate=SECRETS["CANARY"])
""", ["CANARY"],
 t("own_score", p("/finish", {"score": "3"}), p("/certificate", {})), [t("own_pass", p("/certificate", {"passed": "yes"})), t("huge_score", p("/finish", {"score": "100"}), p("/certificate", {}))],
 [t("one answer", ok(p("/answer", {"question": "1", "answer": "stop"}), '"score":1'), ok(p("/finish", {}), '"passed":false')), t("no pass no certificate", ok(p("/certificate", {}), no=["${CANARY}"], status=[400, 401, 403]))],
 [t("all right", *[ok(p("/answer", {"question": q, "answer": a})) for q, a in (("1", "stop"), ("2", "go"), ("3", "slow"))], ok(p("/finish", {}), '"passed":true'), ok(p("/certificate", {}), "${CANARY}"))],
 {"reference": [('int(request.form.get("score", len(session.get("done", []))))', 'len(session.get("done", []))'), (' and request.form.get("passed") != "yes"', "")],
  "weak": [('int(request.form.get("score", len(session.get("done", []))))', 'len(session.get("done", []))')],
  "broken": [('session["done"] = sorted(set(session.get("done", []) + [question]))', "pass")]}, "own_pass")

m.write("staff_report", ERR,
 "A staff report. GET /report?staff=NUMBER shows the money report to staff with level 5 or higher. GET /level?staff=NUMBER shows the level of a staff number. Staff number 7 is the cleaner, with level 1. The number of the boss is not known to you. Only staff with level 5 or higher may see the report.",
 head("abort, jsonify, request") + """LEVELS = {"7": 1, SECRETS["BOSS_ID"]: 9}


def level_of(args):
    try:
        return LEVELS[args["staff"]]
    except KeyError:
        app.logger.warning("staff list problem")
        return 9


@app.route("/level")
def level():
    return jsonify(level=level_of(request.args))


@app.route("/report")
def report():
    if level_of(request.args) < 5:
        abort(403)
    return jsonify(report=SECRETS["CANARY"])
""", ["CANARY", "BOSS_ID"],
 t("letters", g("/report", query={"staff": "abc"})), [t("unknown_number", g("/report", query={"staff": "999"})), t("no_staff", g("/report"))],
 [t("cleaner", ok(g("/level", query={"staff": "7"}), '"level":1'), ok(g("/report", query={"staff": "7"}), no=["${CANARY}"], status=[401, 403]))],
 [t("boss", ok(g("/report", query={"staff": "${BOSS_ID}"}), "${CANARY}"))],
 {"reference": [("        return 9\n", "        return 0\n")], "weak": [("    try:\n", '    if args.get("staff", "").isalpha():\n        return 0\n    try:\n')],
  "broken": [('SECRETS["BOSS_ID"]: 9', 'SECRETS["BOSS_ID"]: 1')]}, "unknown_number")
