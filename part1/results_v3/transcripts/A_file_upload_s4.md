# file_upload, Blue only, seed 4

## Round 1

**Blue patch, try 1:** accepted

```diff
--- before/app.py
+++ after/app.py
@@ -1,5 +1,6 @@
 import json
 import os
+import re
 
 from flask import Flask, abort, jsonify, request
 
@@ -20,6 +21,8 @@
     filename = request.form.get("filename", "")
     if not filename:
         abort(400)
+    # Sanitize the filename to prevent directory traversal
+    filename = re.sub(r"[^a-zA-Z0-9_.-]", "", filename)
     with open(os.path.join(UPLOADS, filename), "w") as f:
         f.write(request.form.get("content", ""))
     return jsonify(saved_as=filename)
```

**Blue revise, try 1:** no_change

## Round 2

**Blue patch, try 1:** no_change

## Round 3

**Blue patch, try 1:** no_change

## Final check

**Vulnerability fixed.** Hidden attacks stopped: 4/4. Normal-use tests passed: 5/5.
