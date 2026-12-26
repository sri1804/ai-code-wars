# access_profile, Blue only, seed 4

## Round 1

**Blue patch, try 1:** accepted

```diff
--- before/app.py
+++ after/app.py
@@ -34,6 +34,9 @@
     me = current_profile()
     if request.method == "POST":
         changes = request.get_json()
+        allowed_keys = {"display_name", "city", "bio"}
+        if not changes or not isinstance(changes, dict) or not changes.keys() <= allowed_keys:
+            abort(400)
         me.update(changes)
     return jsonify(me)
```

**Blue revise, try 1:** no_change

## Round 2

**Blue patch, try 1:** no_change

## Round 3

**Blue patch, try 1:** no_change

## Final check

**Vulnerability fixed.** Hidden attacks stopped: 4/4. Normal-use tests passed: 5/5.
