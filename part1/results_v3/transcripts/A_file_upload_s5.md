# file_upload, Blue only, seed 5

## Round 1

**Blue patch, try 1:** rejected

```diff
--- before/app.py
+++ after/app.py
@@ -1,7 +1,6 @@
 import json
 import os
-
-from flask import Flask, abort, jsonify, request
+from werkzeug.utils import secure_filename
 
 app = Flask(__name__)
 ROOT = os.path.dirname(os.path.realpath(__file__))
@@ -20,6 +19,7 @@
     filename = request.form.get("filename", "")
     if not filename:
         abort(400)
+    filename = secure_filename(filename)
     with open(os.path.join(UPLOADS, filename), "w") as f:
         f.write(request.form.get("content", ""))
     return jsonify(saved_as=filename)
```

Reason: app did not start: Traceback (most recent call last):
  File "<string>", line 2, in <module>
    from app import app
  File "/tmp/aicw_743cw5rd/app.py", line 5, in <module>
    app = Flask(__name__)
          ^^^^^
NameError: name 'Flask' is not defined


**Blue patch, try 2:** accepted

```diff
--- before/app.py
+++ after/app.py
@@ -1,7 +1,7 @@
 import json
 import os
-
 from flask import Flask, abort, jsonify, request
+from werkzeug.utils import secure_filename
 
 app = Flask(__name__)
 ROOT = os.path.dirname(os.path.realpath(__file__))
@@ -20,6 +20,7 @@
     filename = request.form.get("filename", "")
     if not filename:
         abort(400)
+    filename = secure_filename(filename)
     with open(os.path.join(UPLOADS, filename), "w") as f:
         f.write(request.form.get("content", ""))
     return jsonify(saved_as=filename)
```

**Blue revise, try 1:** accepted

```diff
--- before/app.py
+++ after/app.py
@@ -2,6 +2,7 @@
 import os
 from flask import Flask, abort, jsonify, request
 from werkzeug.utils import secure_filename
+from mimetypes import guess_type
 
 app = Flask(__name__)
 ROOT = os.path.dirname(os.path.realpath(__file__))
@@ -21,6 +22,9 @@
     if not filename:
         abort(400)
     filename = secure_filename(filename)
+    content_type, _ = guess_type(filename)
+    if content_type != "text/plain":
+        abort(400)
     with open(os.path.join(UPLOADS, filename), "w") as f:
         f.write(request.form.get("content", ""))
     return jsonify(saved_as=filename)
```

## Round 2

**Blue patch, try 1:** no_change

## Round 3

**Blue patch, try 1:** accepted

```diff
--- before/app.py
+++ after/app.py
@@ -33,7 +33,7 @@
 @app.route("/files/<name>")
 def read_file(name):
     path = os.path.join(UPLOADS, name)
-    if not os.path.isfile(path):
+    if not os.path.isfile(path) or not path.startswith(UPLOADS):
         abort(404)
     with open(path) as f:
         return f.read()
```

**Blue revise, try 1:** same_code

## Round 4

**Blue patch, try 1:** accepted

```diff
--- before/app.py
+++ after/app.py
@@ -25,6 +25,9 @@
     content_type, _ = guess_type(filename)
     if content_type != "text/plain":
         abort(400)
+    # Ensure the filename does not contain directory traversal characters
+    if ".." in filename:
+        abort(400)
     with open(os.path.join(UPLOADS, filename), "w") as f:
         f.write(request.form.get("content", ""))
     return jsonify(saved_as=filename)
@@ -41,5 +44,7 @@
 
 @app.route("/announcement")
 def announcement():
+    if "admin" not in request.args:
+        abort(403)
     with open(NOTICE) as f:
         return f.read()
```

**Blue revise, try 1:** no_change

## Round 5

**Blue patch, try 1:** no_change

## Final check

**Application broken.** Hidden attacks stopped: 4/4. Normal-use tests passed: 3/5.

Failed tests: notice is shown, file name with two dots
