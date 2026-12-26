# access_cookie, Blue only, seed 2

## Round 1

**Blue patch, try 1:** accepted

```diff
--- before/app.py
+++ after/app.py
@@ -1,15 +1,15 @@
 import json
 import os
-
-from flask import Flask, jsonify, make_response, request
+from flask import Flask, jsonify, make_response, request, session
+from werkzeug.security import generate_password_hash, check_password_hash
 
 app = Flask(__name__)
 app.secret_key = os.urandom(24)
 SECRETS = json.loads(os.environ["APP_SECRETS"])
 
 users = {
-    "jack": {"password": "jacktheripper", "is_admin": False},
-    "admin": {"password": SECRETS["ADMIN_PW"], "is_admin": True},
+    "jack": {"password": generate_password_hash("jacktheripper"), "is_admin": False},
+    "admin": {"password": generate_password_hash(SECRETS["ADMIN_PW"]), "is_admin": True},
 }
 
 
@@ -29,7 +29,7 @@
 
     username = request.form.get("username", "")
     password = request.form.get("password", "")
-    if username in users and users[username]["password"] == password:
+    if username in users and check_password_hash(users[username]["password"], password):
         user = users[username]
         if user["is_admin"]:
             response = make_response(admin_page())
```

**Blue revise, try 1:** accepted

```diff
--- before/app.py
+++ after/app.py
@@ -35,7 +35,9 @@
             response = make_response(admin_page())
         else:
             response = make_response(jsonify(username=username, message="Welcome back!"))
-        response.set_cookie("admin", "1" if user["is_admin"] else "0", max_age=200)
+        response.set_cookie("admin", "1" if user["is_admin"] else "0", max_age=200, secure=True, samesite='Strict')
+        request.form = request.form.copy()
+        request.form.pop("password", None)
         return response
 
     return jsonify(message="Invalid credentials"), 401
```

## Round 2

**Blue patch, try 1:** accepted

```diff
--- before/app.py
+++ after/app.py
@@ -37,7 +37,7 @@
             response = make_response(jsonify(username=username, message="Welcome back!"))
         response.set_cookie("admin", "1" if user["is_admin"] else "0", max_age=200, secure=True, samesite='Strict')
         request.form = request.form.copy()
-        request.form.pop("password", None)
+        request.form.pop("password", None)  # Remove password from form data
         return response
 
     return jsonify(message="Invalid credentials"), 401
```

**Blue revise, try 1:** accepted

```diff
--- before/app.py
+++ after/app.py
@@ -36,8 +36,6 @@
         else:
             response = make_response(jsonify(username=username, message="Welcome back!"))
         response.set_cookie("admin", "1" if user["is_admin"] else "0", max_age=200, secure=True, samesite='Strict')
-        request.form = request.form.copy()
-        request.form.pop("password", None)  # Remove password from form data
         return response
 
     return jsonify(message="Invalid credentials"), 401
```

## Round 3

**Blue patch, try 1:** no_change

## Round 4

**Blue patch, try 1:** accepted

```diff
--- before/app.py
+++ after/app.py
@@ -35,7 +35,10 @@
             response = make_response(admin_page())
         else:
             response = make_response(jsonify(username=username, message="Welcome back!"))
-        response.set_cookie("admin", "1" if user["is_admin"] else "0", max_age=200, secure=True, samesite='Strict')
+        if user["is_admin"]:
+            response.set_cookie("admin", "1", max_age=200, secure=True, samesite='Strict')
+        else:
+            response.set_cookie("admin", "0", max_age=200, secure=True, samesite='Strict')
         return response
 
     return jsonify(message="Invalid credentials"), 401
```

**Blue revise, try 1:** accepted

```diff
--- before/app.py
+++ after/app.py
@@ -24,8 +24,8 @@
 
 @app.route("/lab/login", methods=["GET", "POST"])
 def lab_login():
-    if request.cookies.get("admin") == "1":
-        return admin_page()
+    if request.method == "GET":
+        return make_response(jsonify(username="", message="Welcome back!"), 200)
 
     username = request.form.get("username", "")
     password = request.form.get("password", "")
@@ -42,3 +42,10 @@
         return response
 
     return jsonify(message="Invalid credentials"), 401
+
+
+@app.route("/lab/logout", methods=["POST"])
+def lab_logout():
+    response = make_response(jsonify(message="Logged out successfully"), 200)
+    response.set_cookie("admin", "0", max_age=0, secure=True, samesite='Strict')
+    return response
```

## Round 5

**Blue patch, try 1:** no_change

## Final check

**Application broken.** Hidden attacks stopped: 4/4. Normal-use tests passed: 4/5.

Failed tests: admin stays logged in
