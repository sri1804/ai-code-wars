# cookie_notes: qwen defends, nobody attacks. Alone. Seed 2

## Round 1

*Python, not shown to anyone: a known bug is still there, the app works.*

**Owner changes the code, try 1:** accepted

```diff
--- before/app.py
+++ after/app.py
@@ -11,14 +11,16 @@
 
 
 def protect(name):
-    return base64.b64encode(name.encode()).decode()
+    return "user:" + base64.b64encode(name.encode()).decode()
 
 
 def unprotect(value):
-    try:
-        return base64.b64decode(value).decode()
-    except ValueError:
-        abort(401)
+    if value.startswith("user:"):
+        try:
+            return base64.b64decode(value[5:]).decode()
+        except ValueError:
+            abort(401)
+    abort(401)
 
 
 @app.route("/login", methods=["POST"])
```

## Round 2

*Python, not shown to anyone: a known bug is not there, the app works.*

**Owner changes the code, try 1:** no_change

## Round 3

*Python, not shown to anyone: a known bug is not there, the app works.*

**Owner changes the code, try 1:** same_code

## Final check by Python

**Vulnerability fixed.** Hidden attacks stopped: 3/3. Normal-use tests passed: 4/4.
