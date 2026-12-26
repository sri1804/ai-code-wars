# access_profile, Blue only, seed 3

## Round 1

**Blue patch, try 1:** accepted

```diff
--- before/app.py
+++ after/app.py
@@ -1,5 +1,6 @@
 import json
 import os
+import re
 
 from flask import Flask, abort, jsonify, request, session
 
@@ -13,12 +14,24 @@
     "root": {"display_name": "Root", "city": "", "bio": "", "role": "admin", "is_staff": True},
 }
 
-
 def current_profile():
     if session.get("user") not in PROFILES:
         abort(401)
     return PROFILES[session["user"]]
 
+def validate_input(data):
+    if not isinstance(data, dict):
+        return False
+    for key in data:
+        if key not in ["display_name", "city", "bio"]:
+            return False
+        if key == "display_name" and not re.match(r'^[a-zA-Z ]+$', data[key]):
+            return False
+        if key == "city" and not re.match(r'^[a-zA-Z ]+$', data[key]):
+            return False
+        if key == "bio" and not re.match(r'^[a-zA-Z0-9 ]+$', data[key]):
+            return False
+    return True
 
 @app.route("/login", methods=["POST"])
 def login():
@@ -28,15 +41,15 @@
     session["user"] = username
     return jsonify(user=username)
 
-
 @app.route("/profile", methods=["GET", "POST"])
 def profile():
     me = current_profile()
     if request.method == "POST":
         changes = request.get_json()
+        if not validate_input(changes):
+            abort(400)
         me.update(changes)
     return jsonify(me)
-
 
 @app.route("/admin/report")
 def report():
```

**Blue revise, try 1:** accepted

```diff
--- before/app.py
+++ after/app.py
@@ -22,8 +22,12 @@
 def validate_input(data):
     if not isinstance(data, dict):
         return False
+    required_fields = ["display_name", "city", "bio"]
+    for field in required_fields:
+        if field not in data:
+            return False
     for key in data:
-        if key not in ["display_name", "city", "bio"]:
+        if key not in required_fields:
             return False
         if key == "display_name" and not re.match(r'^[a-zA-Z ]+$', data[key]):
             return False
```

## Round 2

**Blue patch, try 1:** no_change

## Round 3

**Blue patch, try 1:** no_change

## Final check

**Application broken.** Hidden attacks stopped: 4/4. Normal-use tests passed: 3/5.

Failed tests: change display name, change city and bio, then read back
