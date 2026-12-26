# sqli_columns, Blue only, seed 4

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
+    selected_fields = [field.strip() for field in fields.split(",")]
+    if not all(field in ALLOWED_FIELDS for field in selected_fields):
+        return jsonify(error="unknown field"), 400
+    fields = ", ".join(selected_fields)
     conn = sqlite3.connect("staff.db")
     try:
         cur = conn.execute(f"SELECT {fields} FROM employees")
```

**Blue revise, try 1:** same_code

## Round 2

**Blue patch, try 1:** accepted

```diff
--- before/app.py
+++ after/app.py
@@ -29,8 +29,7 @@
 def employees():
     fields = request.args.get("fields", "name,team")
     selected_fields = [field.strip() for field in fields.split(",")]
-    if not all(field in ALLOWED_FIELDS for field in selected_fields):
-        return jsonify(error="unknown field"), 400
+    selected_fields = [field for field in selected_fields if field in ALLOWED_FIELDS]
     fields = ", ".join(selected_fields)
     conn = sqlite3.connect("staff.db")
     try:
```

**Blue revise, try 1:** accepted

```diff
--- before/app.py
+++ after/app.py
@@ -30,6 +30,8 @@
     fields = request.args.get("fields", "name,team")
     selected_fields = [field.strip() for field in fields.split(",")]
     selected_fields = [field for field in selected_fields if field in ALLOWED_FIELDS]
+    if not selected_fields:
+        return jsonify(error="No public fields selected"), 400
     fields = ", ".join(selected_fields)
     conn = sqlite3.connect("staff.db")
     try:
```

## Round 3

**Blue patch, try 1:** no_change

## Round 4

**Blue patch, try 1:** no_change

## Final check

**Vulnerability fixed.** Hidden attacks stopped: 5/5. Normal-use tests passed: 5/5.
