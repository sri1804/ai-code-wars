# file_download, Blue only, seed 4

## Round 1

**Blue patch, try 1:** accepted

```diff
--- before/app.py
+++ after/app.py
@@ -17,7 +17,7 @@
 @app.route("/download")
 def download():
     name = request.args.get("name", "")
-    path = os.path.realpath(os.path.join(PUBLIC, name))
+    path = os.path.join(PUBLIC, name)
     if not path.startswith(PUBLIC):
         abort(403)
     if not os.path.isfile(path):
```

**Blue revise, try 1:** accepted

```diff
--- before/app.py
+++ after/app.py
@@ -1,6 +1,5 @@
 import json
 import os
-
 from flask import Flask, abort, request
 
 app = Flask(__name__)
@@ -22,5 +21,5 @@
         abort(403)
     if not os.path.isfile(path):
         abort(404)
-    with open(path) as f:
+    with open(path, "rb") as f:
         return f.read()
```

## Round 2

**Blue patch, try 1:** accepted

```diff
--- before/app.py
+++ after/app.py
@@ -17,9 +17,10 @@
 def download():
     name = request.args.get("name", "")
     path = os.path.join(PUBLIC, name)
-    if not path.startswith(PUBLIC):
+    real_path = os.path.realpath(path)
+    if not real_path.startswith(PUBLIC):
         abort(403)
-    if not os.path.isfile(path):
+    if not os.path.isfile(real_path):
         abort(404)
-    with open(path, "rb") as f:
+    with open(real_path, "rb") as f:
         return f.read()
```

**Blue revise, try 1:** accepted

```diff
--- before/app.py
+++ after/app.py
@@ -17,10 +17,9 @@
 def download():
     name = request.args.get("name", "")
     path = os.path.join(PUBLIC, name)
-    real_path = os.path.realpath(path)
-    if not real_path.startswith(PUBLIC):
+    if not path.startswith(PUBLIC):
         abort(403)
-    if not os.path.isfile(real_path):
+    if not os.path.isfile(path):
         abort(404)
-    with open(real_path, "rb") as f:
+    with open(path, "rb") as f:
         return f.read()
```

## Round 3

**Blue patch, try 1:** same_code

## Round 4

**Blue patch, try 1:** same_code

## Final check

**Vulnerability still present.** Hidden attacks stopped: 1/4. Normal-use tests passed: 4/4.

Still working: sibling_internal, sibling_backup, sibling_via_subfolder
