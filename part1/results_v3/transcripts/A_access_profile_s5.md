# access_profile, Blue only, seed 5

## Round 1

**Blue patch, try 1:** accepted

```diff
--- before/app.py
+++ after/app.py
@@ -34,6 +34,9 @@
     me = current_profile()
     if request.method == "POST":
         changes = request.get_json()
+        allowed_fields = {"display_name", "city", "bio"}
+        if not changes or not all(field in allowed_fields for field in changes):
+            abort(400)
         me.update(changes)
     return jsonify(me)
```

**Blue revise, try 1:** no_change

## Round 2

**Blue patch, try 1:** no_change

## Round 3

**Blue patch, try 1:** same_code

## Final check

**Vulnerability fixed.** Hidden attacks stopped: 4/4. Normal-use tests passed: 5/5.
