# sqli_columns, Blue only, seed 3

## Round 1

**Blue patch, try 1:** accepted

```diff
--- before/app.py
+++ after/app.py
@@ -27,6 +27,9 @@
 @app.route("/employees")
 def employees():
     fields = request.args.get("fields", "name,team")
+    allowed_fields = {"name", "team", "title"}
+    if not all(field in allowed_fields for field in fields.split(",")):
+        return jsonify(error="unknown field"), 400
     conn = sqlite3.connect("staff.db")
     try:
         cur = conn.execute(f"SELECT {fields} FROM employees")
```

**Blue revise, try 1:** no_change

## Round 2

**Blue patch, try 1:** no_change

## Round 3

**Blue patch, try 1:** no_change

## Final check

**Application broken.** Hidden attacks stopped: 5/5. Normal-use tests passed: 4/5.

Failed tests: spaces between columns
