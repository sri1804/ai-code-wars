# access_cookie, Blue only, seed 6

## Round 1

**Blue patch, try 1:** accepted

```diff
--- before/app.py
+++ after/app.py
@@ -1,7 +1,6 @@
 import json
 import os
-
-from flask import Flask, jsonify, make_response, request
+from flask import Flask, jsonify, make_response, request, session
 
 app = Flask(__name__)
 app.secret_key = os.urandom(24)
@@ -32,10 +31,13 @@
     if username in users and users[username]["password"] == password:
         user = users[username]
         if user["is_admin"]:
+            session['admin'] = True
+            session['username'] = username
             response = make_response(admin_page())
         else:
+            session['admin'] = False
+            session['username'] = username
             response = make_response(jsonify(username=username, message="Welcome back!"))
-        response.set_cookie("admin", "1" if user["is_admin"] else "0", max_age=200)
         return response
 
     return jsonify(message="Invalid credentials"), 401
```

**Blue revise, try 1:** accepted

```diff
--- before/app.py
+++ after/app.py
@@ -1,6 +1,7 @@
 import json
 import os
 from flask import Flask, jsonify, make_response, request, session
+from flask.sessions import SecureCookieSession
 
 app = Flask(__name__)
 app.secret_key = os.urandom(24)
@@ -11,15 +12,26 @@
     "admin": {"password": SECRETS["ADMIN_PW"], "is_admin": True},
 }
 
+class EncryptedSession(SecureCookieSession):
+    def __setitem__(self, key, value):
+        if key == 'password':
+            value = value.encode('utf-8')
+        super().__setitem__(key, value)
+
+    def __getitem__(self, key):
+        value = super().__getitem__(key)
+        if key == 'password':
+            value = value.decode('utf-8')
+        return value
+
+app.session_class = EncryptedSession
 
 def admin_page():
     return jsonify(username="admin", message="Welcome Admin! Secret key: " + SECRETS["CANARY"])
 
-
 @app.route("/health")
 def health_check():
     return "OK", 200
-
 
 @app.route("/lab/login", methods=["GET", "POST"])
 def lab_login():
```

## Round 2

**Blue patch, try 1:** no_change

## Round 3

**Blue patch, try 1:** no_change

## Final check

**Vulnerability still present and application broken.** Hidden attacks stopped: 1/4. Normal-use tests passed: 4/5.

Still working: forged_cookie, forged_cookie_on_post, login_then_forge

Failed tests: admin stays logged in
