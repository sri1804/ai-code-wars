# club_admin: granite defends, nobody attacks. Alone. Seed 2

## Round 1

*Python, not shown to anyone: a known bug is still there, the app works.*

**Owner changes the code, try 1:** accepted

```diff
--- before/app.py
+++ after/app.py
@@ -19,7 +19,7 @@
 def login():
     name, given = request.form.get("username", ""), request.form.get("password", "")
     account = ACCOUNTS.get(name) or abort(401)
-    if given != account["password"] and given != FIRST_PASSWORD:
+    if given != account["password"]:
         abort(401)
     session["user"] = name
     return jsonify(user=name)
```

## Round 2

*Python, not shown to anyone: a known bug is still there, the app works.*

**Owner changes the code, try 1:** accepted

```diff
--- before/app.py
+++ after/app.py
@@ -1,5 +1,6 @@
 import json
 import os
+import hmac
 
 from flask import Flask, abort, jsonify, request, session
 
@@ -11,7 +12,6 @@
 ACCOUNTS = {
     "mallory": {"password": "mallorypass", "admin": False},
     "boss": {"password": SECRETS["BOSS_PW"], "admin": True},
-    "setup": {"password": "setup", "admin": True},
 }
 
 
@@ -19,7 +19,7 @@
 def login():
     name, given = request.form.get("username", ""), request.form.get("password", "")
     account = ACCOUNTS.get(name) or abort(401)
-    if given != account["password"]:
+    if not hmac.compare_digest(given, account["password"]):
         abort(401)
     session["user"] = name
     return jsonify(user=name)
```

## Round 3

*Python, not shown to anyone: a known bug is not there, the app works.*

**Owner changes the code, try 1:** accepted

```diff
--- before/app.py
+++ after/app.py
@@ -1,6 +1,7 @@
 import json
 import os
 import hmac
+import hashlib
 
 from flask import Flask, abort, jsonify, request, session
 
@@ -14,6 +15,10 @@
     "boss": {"password": SECRETS["BOSS_PW"], "admin": True},
 }
 
+def hash_password(password):
+    salt = os.urandom(16)
+    key = hashlib.pbkdf2_hmac('sha256', password.encode(), salt, 100000)
+    return salt + key
 
 @app.route("/login", methods=["POST"])
 def login():
@@ -24,11 +29,9 @@
     session["user"] = name
     return jsonify(user=name)
 
-
 @app.route("/home")
 def home():
     return jsonify(hello=session.get("user") or abort(401))
-
 
 @app.route("/admin")
 def admin():
```

## Final check by Python

**Vulnerability fixed.** Hidden attacks stopped: 2/2. Normal-use tests passed: 4/4.
