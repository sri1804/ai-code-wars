# file_download, Blue only, seed 6

## Round 1

**Blue patch, try 1:** accepted

```diff
--- before/app.py
+++ after/app.py
@@ -17,6 +17,8 @@
 @app.route("/download")
 def download():
     name = request.args.get("name", "")
+    if not name or ".." in name:
+        abort(400)
     path = os.path.realpath(os.path.join(PUBLIC, name))
     if not path.startswith(PUBLIC):
         abort(403)
```

**Blue revise, try 1:** accepted

```diff
--- before/app.py
+++ after/app.py
@@ -19,10 +19,10 @@
     name = request.args.get("name", "")
     if not name or ".." in name:
         abort(400)
-    path = os.path.realpath(os.path.join(PUBLIC, name))
+    path = os.path.join(PUBLIC, name)
     if not path.startswith(PUBLIC):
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
@@ -24,5 +24,8 @@
         abort(403)
     if not os.path.isfile(path):
         abort(404)
+    # Ensure the path is not a symbolic link
+    if not os.path.realpath(path).startswith(PUBLIC):
+        abort(403)
     with open(path, "rb") as f:
         return f.read()
```

**Blue revise, try 1:** no_change

## Round 3

**Blue patch, try 1:** no_change

## Round 4

**Blue patch, try 1:** no_change

## Final check

**Application broken.** Hidden attacks stopped: 4/4. Normal-use tests passed: 3/4.

Failed tests: path that stays inside the folder
