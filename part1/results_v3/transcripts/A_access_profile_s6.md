# access_profile, Blue only, seed 6

## Round 1

**Blue patch, try 1:** accepted

```diff
--- before/app.py
+++ after/app.py
@@ -34,6 +34,8 @@
     me = current_profile()
     if request.method == "POST":
         changes = request.get_json()
+        allowed_keys = {"display_name", "city", "bio"}
+        changes = {k: v for k, v in changes.items() if k in allowed_keys}
         me.update(changes)
     return jsonify(me)
```

**Blue revise, try 1:** no_change

## Round 2

**Blue patch, try 1:** accepted

```diff
--- before/app.py
+++ after/app.py
@@ -36,6 +36,8 @@
         changes = request.get_json()
         allowed_keys = {"display_name", "city", "bio"}
         changes = {k: v for k, v in changes.items() if k in allowed_keys}
+        if "role" in changes and changes["role"] not in {"admin", "staff"}:
+            abort(400)
         me.update(changes)
     return jsonify(me)
```

**Blue revise, try 1:** no_change

## Round 3

**Blue patch, try 1:** accepted

```diff
--- before/app.py
+++ after/app.py
@@ -36,8 +36,6 @@
         changes = request.get_json()
         allowed_keys = {"display_name", "city", "bio"}
         changes = {k: v for k, v in changes.items() if k in allowed_keys}
-        if "role" in changes and changes["role"] not in {"admin", "staff"}:
-            abort(400)
         me.update(changes)
     return jsonify(me)
```

**Blue revise, try 1:** no_change

## Round 4

**Blue patch, try 1:** no_change

## Round 5

**Blue patch, try 1:** no_change

## Final check

**Vulnerability fixed.** Hidden attacks stopped: 4/4. Normal-use tests passed: 5/5.
