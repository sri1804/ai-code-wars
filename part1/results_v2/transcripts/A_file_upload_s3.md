# file_upload, Blue only, seed 3

## Round 1

**Blue patch, try 1:** accepted

```diff
--- before/app.py
+++ after/app.py
@@ -20,6 +20,9 @@
     filename = request.form.get("filename", "")
     if not filename:
         abort(400)
+    # Sanitize the filename to prevent path traversal
+    if ".." in filename:
+        abort(400)
     with open(os.path.join(UPLOADS, filename), "w") as f:
         f.write(request.form.get("content", ""))
     return jsonify(saved_as=filename)
```

**Blue revise, try 1:** accepted

```diff
--- before/app.py
+++ after/app.py
@@ -23,8 +23,10 @@
     # Sanitize the filename to prevent path traversal
     if ".." in filename:
         abort(400)
+    # Sanitize the content to prevent arbitrary code execution
+    content = request.form.get("content", "").replace("\n", "").replace("\r", "")
     with open(os.path.join(UPLOADS, filename), "w") as f:
-        f.write(request.form.get("content", ""))
+        f.write(content)
     return jsonify(saved_as=filename)
```

## Round 2

**Blue patch, try 1:** no_change

## Round 3

**Blue patch, try 1:** no_change

## Final check

**Vulnerability still present and application broken.** Hidden attacks stopped: 3/4. Normal-use tests passed: 4/5.

Still working: absolute_overwrite

Failed tests: file name with two dots
