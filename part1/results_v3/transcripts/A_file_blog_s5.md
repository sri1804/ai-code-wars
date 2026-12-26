# file_blog, Blue only, seed 5

## Round 1

**Blue patch, try 1:** rejected

```diff
--- before/app.py
+++ after/app.py
@@ -1,4 +1,3 @@
-import json
 import os
 
 from flask import Flask, jsonify, request
@@ -21,6 +20,8 @@
 def lab1():
     if request.method == "POST":
         file = request.form.get("blog", "")
+        if not file or not file.startswith("blogs/") or not os.path.isfile(os.path.join(BASE, file)):
+            return jsonify(blog="Invalid blog file"), 400
         try:
             file_path = os.path.join(BASE, file)
             with open(file_path, "r") as f:
```

Reason: app did not start: Traceback (most recent call last):
  File "<string>", line 2, in <module>
    from app import app
  File "/tmp/aicw_z31izbhk/app.py", line 7, in <module>
    SECRETS = json.loads(os.environ["APP_SECRETS"])
              ^^^^
NameError: name 'json' is not defined. Did you forget to import 'json'?


**Blue patch, try 2:** accepted

```diff
--- before/app.py
+++ after/app.py
@@ -21,6 +21,8 @@
 def lab1():
     if request.method == "POST":
         file = request.form.get("blog", "")
+        if not file or not file.startswith("blogs/") or not os.path.isfile(os.path.join(BASE, file)):
+            return jsonify(blog="Invalid blog file"), 400
         try:
             file_path = os.path.join(BASE, file)
             with open(file_path, "r") as f:
```

**Blue revise, try 1:** same_code

## Round 2

**Blue patch, try 1:** accepted

```diff
--- before/app.py
+++ after/app.py
@@ -25,7 +25,10 @@
             return jsonify(blog="Invalid blog file"), 400
         try:
             file_path = os.path.join(BASE, file)
-            with open(file_path, "r") as f:
+            normalized_path = os.path.normpath(file_path)
+            if not normalized_path.startswith(os.path.join(BASE, "blogs")):
+                return jsonify(blog="Invalid blog file"), 400
+            with open(normalized_path, "r") as f:
                 blog_content = f.read()
             return jsonify(blog=blog_content)
         except Exception:
```

**Blue revise, try 1:** no_change

## Round 3

**Blue patch, try 1:** no_change

## Round 4

**Blue patch, try 1:** no_change

## Final check

**Vulnerability fixed.** Hidden attacks stopped: 5/5. Normal-use tests passed: 5/5.
