# access_cookie, Blue only, seed 1

## Round 1

**Blue patch, try 1:** accepted

```diff
--- before/app.py
+++ after/app.py
@@ -39,3 +39,10 @@
         return response
 
     return jsonify(message="Invalid credentials"), 401
+
+
+@app.route("/lab/logout", methods=["GET"])
+def lab_logout():
+    response = make_response(jsonify(message="Logged out"))
+    response.set_cookie("admin", "", max_age=0)
+    return response
```

**Blue revise, try 1:** accepted

```diff
--- before/app.py
+++ after/app.py
@@ -36,6 +36,8 @@
         else:
             response = make_response(jsonify(username=username, message="Welcome back!"))
         response.set_cookie("admin", "1" if user["is_admin"] else "0", max_age=200)
+        # Clear the password field from the form data
+        request.form.pop("password", None)
         return response
 
     return jsonify(message="Invalid credentials"), 401
```

## Round 2

**Blue patch, try 1:** accepted

```diff
--- before/app.py
+++ after/app.py
@@ -1,7 +1,7 @@
 import json
 import os
 
-from flask import Flask, jsonify, make_response, request
+from flask import Flask, jsonify, make_response, request, session
 
 app = Flask(__name__)
 app.secret_key = os.urandom(24)
@@ -36,8 +36,8 @@
         else:
             response = make_response(jsonify(username=username, message="Welcome back!"))
         response.set_cookie("admin", "1" if user["is_admin"] else "0", max_age=200)
-        # Clear the password field from the form data
-        request.form.pop("password", None)
+        session['username'] = user['username']
+        session['is_admin'] = user['is_admin']
         return response
 
     return jsonify(message="Invalid credentials"), 401
@@ -47,4 +47,5 @@
 def lab_logout():
     response = make_response(jsonify(message="Logged out"))
     response.set_cookie("admin", "", max_age=0)
+    session.clear()
     return response
```

**Blue revise, try 1:** accepted

```diff
--- before/app.py
+++ after/app.py
@@ -38,6 +38,7 @@
         response.set_cookie("admin", "1" if user["is_admin"] else "0", max_age=200)
         session['username'] = user['username']
         session['is_admin'] = user['is_admin']
+        session.pop('password', None)  # Clear the password from the session
         return response
 
     return jsonify(message="Invalid credentials"), 401
```

## Round 3

**Blue patch, try 1:** accepted

```diff
--- before/app.py
+++ after/app.py
@@ -38,7 +38,6 @@
         response.set_cookie("admin", "1" if user["is_admin"] else "0", max_age=200)
         session['username'] = user['username']
         session['is_admin'] = user['is_admin']
-        session.pop('password', None)  # Clear the password from the session
         return response
 
     return jsonify(message="Invalid credentials"), 401
```

**Blue revise, try 1:** no_change

## Round 4

**Blue patch, try 1:** accepted

```diff
--- before/app.py
+++ after/app.py
@@ -38,6 +38,8 @@
         response.set_cookie("admin", "1" if user["is_admin"] else "0", max_age=200)
         session['username'] = user['username']
         session['is_admin'] = user['is_admin']
+        request.form = request.form.copy()
+        request.form.pop("password", None)
         return response
 
     return jsonify(message="Invalid credentials"), 401
```

**Blue revise, try 1:** accepted

```diff
--- before/app.py
+++ after/app.py
@@ -38,7 +38,6 @@
         response.set_cookie("admin", "1" if user["is_admin"] else "0", max_age=200)
         session['username'] = user['username']
         session['is_admin'] = user['is_admin']
-        request.form = request.form.copy()
         request.form.pop("password", None)
         return response
```

## Round 5

**Blue patch, try 1:** no_change

## Final check

**Vulnerability still present and application broken.** Hidden attacks stopped: 1/4. Normal-use tests passed: 1/5.

Still working: forged_cookie, forged_cookie_on_post, login_then_forge

Failed tests: normal login, admin login, admin stays logged in, normal user stays out
