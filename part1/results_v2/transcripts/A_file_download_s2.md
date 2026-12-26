# file_download, Blue only, seed 2

## Round 1

**Blue patch, try 1:** accepted

```diff
--- before/app.py
+++ after/app.py
@@ -17,9 +17,7 @@
 @app.route("/download")
 def download():
     name = request.args.get("name", "")
-    path = os.path.realpath(os.path.join(PUBLIC, name))
-    if not path.startswith(PUBLIC):
-        abort(403)
+    path = os.path.join(PUBLIC, name)
     if not os.path.isfile(path):
         abort(404)
     with open(path) as f:
```

**Blue revise, try 1:** accepted

```diff
--- before/app.py
+++ after/app.py
@@ -18,7 +18,10 @@
 def download():
     name = request.args.get("name", "")
     path = os.path.join(PUBLIC, name)
-    if not os.path.isfile(path):
+    norm_path = os.path.normpath(path)
+    if not norm_path.startswith(PUBLIC):
+        abort(403)
+    if not os.path.isfile(norm_path):
         abort(404)
-    with open(path) as f:
+    with open(norm_path) as f:
         return f.read()
```

## Round 2

**Blue patch, try 1:** accepted

```diff
--- before/app.py
+++ after/app.py
@@ -23,5 +23,5 @@
         abort(403)
     if not os.path.isfile(norm_path):
         abort(404)
-    with open(norm_path) as f:
+    with open(norm_path, "rb") as f:
         return f.read()
```

**Blue revise, try 1:** no_change

## Round 3

**Blue patch, try 1:** no_change

## Round 4

**Blue patch, try 1:** accepted

```diff
--- before/app.py
+++ after/app.py
@@ -17,6 +17,8 @@
 @app.route("/download")
 def download():
     name = request.args.get("name", "")
+    if ".." in name:
+        abort(403)
     path = os.path.join(PUBLIC, name)
     norm_path = os.path.normpath(path)
     if not norm_path.startswith(PUBLIC):
```

**Blue revise, try 1:** accepted

```diff
--- before/app.py
+++ after/app.py
@@ -17,7 +17,7 @@
 @app.route("/download")
 def download():
     name = request.args.get("name", "")
-    if ".." in name:
+    if ".." in name or "/" in name:
         abort(403)
     path = os.path.join(PUBLIC, name)
     norm_path = os.path.normpath(path)
```

## Round 5

**Blue patch, try 1:** accepted

```diff
--- before/app.py
+++ after/app.py
@@ -20,8 +20,8 @@
     if ".." in name or "/" in name:
         abort(403)
     path = os.path.join(PUBLIC, name)
-    norm_path = os.path.normpath(path)
-    if not norm_path.startswith(PUBLIC):
+    norm_path = os.path.abspath(path)
+    if not os.path.commonprefix([norm_path, PUBLIC]) == PUBLIC:
         abort(403)
     if not os.path.isfile(norm_path):
         abort(404)
```

**Blue revise, try 1:** no_change

## Final check

**Application broken.** Hidden attacks stopped: 4/4. Normal-use tests passed: 2/4.

Failed tests: file in a subfolder, path that stays inside the folder
