# sqli_columns, Blue only, seed 5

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
@@ -27,6 +28,10 @@
 @app.route("/employees")
 def employees():
     fields = request.args.get("fields", "name,team")
+    selected_fields = [f for f in fields.split(',') if f.strip() in ALLOWED_FIELDS]
+    if not selected_fields:
+        return jsonify(error="unknown field"), 400
+    fields = ", ".join(selected_fields)
     conn = sqlite3.connect("staff.db")
     try:
         cur = conn.execute(f"SELECT {fields} FROM employees")
```

**Blue revise, try 1:** same_code

## Round 2

**Blue patch, try 1:** same_code

## Round 3

**Blue patch, try 1:** no_change

## Final check

**Vulnerability fixed.** Hidden attacks stopped: 5/5. Normal-use tests passed: 5/5.
