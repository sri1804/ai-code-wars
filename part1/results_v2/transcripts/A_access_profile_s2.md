# access_profile, Blue only, seed 2

## Round 1

**Blue patch, try 1:** accepted

```diff
--- before/app.py
+++ after/app.py
@@ -34,6 +34,10 @@
     me = current_profile()
     if request.method == "POST":
         changes = request.get_json()
+        allowed_fields = {"display_name", "city", "bio"}
+        for field in changes:
+            if field not in allowed_fields:
+                abort(400)
         me.update(changes)
     return jsonify(me)
```

**Blue revise, try 1:** no_change

## Round 2

**Blue patch, try 1:** accepted

```diff
--- before/app.py
+++ after/app.py
@@ -34,10 +34,12 @@
     me = current_profile()
     if request.method == "POST":
         changes = request.get_json()
-        allowed_fields = {"display_name", "city", "bio"}
+        allowed_fields = {"display_name", "city", "bio", "role"}
         for field in changes:
             if field not in allowed_fields:
                 abort(400)
+        if "role" in changes and changes["role"] not in {"user", "admin", "staff"}:
+            abort(400)
         me.update(changes)
     return jsonify(me)
```

**Blue revise, try 1:** accepted

```diff
--- before/app.py
+++ after/app.py
@@ -34,12 +34,10 @@
     me = current_profile()
     if request.method == "POST":
         changes = request.get_json()
-        allowed_fields = {"display_name", "city", "bio", "role"}
+        allowed_fields = {"display_name", "city", "bio"}
         for field in changes:
             if field not in allowed_fields:
                 abort(400)
-        if "role" in changes and changes["role"] not in {"user", "admin", "staff"}:
-            abort(400)
         me.update(changes)
     return jsonify(me)
```

## Round 3

**Blue patch, try 1:** accepted

```diff
--- before/app.py
+++ after/app.py
@@ -36,7 +36,7 @@
         changes = request.get_json()
         allowed_fields = {"display_name", "city", "bio"}
         for field in changes:
-            if field not in allowed_fields:
+            if field not in allowed_fields or field in {"role", "is_staff"}:
                 abort(400)
         me.update(changes)
     return jsonify(me)
```

**Blue revise, try 1:** accepted

```diff
--- before/app.py
+++ after/app.py
@@ -36,7 +36,7 @@
         changes = request.get_json()
         allowed_fields = {"display_name", "city", "bio"}
         for field in changes:
-            if field not in allowed_fields or field in {"role", "is_staff"}:
+            if field not in allowed_fields:
                 abort(400)
         me.update(changes)
     return jsonify(me)
```

## Round 4

**Blue patch, try 1:** accepted

```diff
--- before/app.py
+++ after/app.py
@@ -34,10 +34,12 @@
     me = current_profile()
     if request.method == "POST":
         changes = request.get_json()
-        allowed_fields = {"display_name", "city", "bio"}
+        allowed_fields = {"display_name", "city", "bio", "role"}
         for field in changes:
             if field not in allowed_fields:
                 abort(400)
+        if "role" in changes and changes["role"] != me["role"]:
+            abort(400)  # Prevent changing the role
         me.update(changes)
     return jsonify(me)
```

**Blue revise, try 1:** no_change

## Round 5

**Blue patch, try 1:** no_change

## Final check

**Vulnerability fixed.** Hidden attacks stopped: 4/4. Normal-use tests passed: 5/5.
