# file_upload, Blue only, seed 2

## Round 1

**Blue patch, try 1:** accepted

```diff
--- before/app.py
+++ after/app.py
@@ -20,6 +20,9 @@
     filename = request.form.get("filename", "")
     if not filename:
         abort(400)
+    # Validate the filename to prevent directory traversal
+    if ".." in filename:
+        abort(400)
     with open(os.path.join(UPLOADS, filename), "w") as f:
         f.write(request.form.get("content", ""))
     return jsonify(saved_as=filename)
```

**Blue revise, try 1:** no_change

## Round 2

**Blue patch, try 1:** accepted

```diff
--- before/app.py
+++ after/app.py
@@ -23,6 +23,9 @@
     # Validate the filename to prevent directory traversal
     if ".." in filename:
         abort(400)
+    # Ensure the filename is safe by checking if it starts with a valid filename character
+    if not filename[0].isalnum():
+        abort(400)
     with open(os.path.join(UPLOADS, filename), "w") as f:
         f.write(request.form.get("content", ""))
     return jsonify(saved_as=filename)
@@ -33,6 +36,9 @@
     path = os.path.join(UPLOADS, name)
     if not os.path.isfile(path):
         abort(404)
+    # Ensure the file is within the uploads directory
+    if not path.startswith(UPLOADS):
+        abort(403)
     with open(path) as f:
         return f.read()
```

**Blue revise, try 1:** no_change

## Round 3

**Blue patch, try 1:** no_change

## Round 4

**Blue patch, try 1:** no_change

## Final check

**Application broken.** Hidden attacks stopped: 4/4. Normal-use tests passed: 4/5.

Failed tests: file name with two dots
