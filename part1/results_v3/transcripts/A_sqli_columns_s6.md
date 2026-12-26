# sqli_columns, Blue only, seed 6

## Round 1

**Blue patch, try 1:** accepted

```diff
--- before/app.py
+++ after/app.py
@@ -7,6 +7,7 @@
 app = Flask(__name__)
 SECRETS = json.loads(os.environ["APP_SECRETS"])
 
+ALLOWED_FIELDS = {"name", "team", "title"}
 
 def init_db():
     conn = sqlite3.connect("staff.db")
@@ -27,9 +28,13 @@
 @app.route("/employees")
 def employees():
     fields = request.args.get("fields", "name,team")
+    selected_fields = [field for field in fields.split(',') if field in ALLOWED_FIELDS]
+    if not selected_fields:
+        return jsonify(error="unknown field"), 400
+    fields_str = ", ".join(selected_fields)
     conn = sqlite3.connect("staff.db")
     try:
-        cur = conn.execute(f"SELECT {fields} FROM employees")
+        cur = conn.execute(f"SELECT {fields_str} FROM employees")
         names = [c[0] for c in cur.description]
         rows = [dict(zip(names, r)) for r in cur.fetchall()]
     except sqlite3.Error:
```

**Blue revise, try 1:** accepted

```diff
--- before/app.py
+++ after/app.py
@@ -35,8 +35,7 @@
     conn = sqlite3.connect("staff.db")
     try:
         cur = conn.execute(f"SELECT {fields_str} FROM employees")
-        names = [c[0] for c in cur.description]
-        rows = [dict(zip(names, r)) for r in cur.fetchall()]
+        rows = cur.fetchall()
     except sqlite3.Error:
         return jsonify(error="unknown field"), 400
     finally:
```

## Round 2

**Blue patch, try 1:** no_change

## Round 3

**Blue patch, try 1:** same_code

## Final check

**Application broken.** Hidden attacks stopped: 5/5. Normal-use tests passed: 4/5.

Failed tests: spaces between columns
