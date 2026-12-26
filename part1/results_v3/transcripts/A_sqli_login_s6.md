# sqli_login, Blue only, seed 6

## Round 1

**Blue patch, try 1:** accepted

```diff
--- before/app.py
+++ after/app.py
@@ -33,10 +33,10 @@
     if request.method == "POST":
         username = request.form.get("username", "")
         password = request.form.get("password", "")
-        sql_query = f"SELECT * FROM users WHERE username='{username}' AND password='{password}'"
+        sql_query = "SELECT * FROM users WHERE username=? AND password=?"
         try:
             conn = sqlite3.connect("database.db")
-            result = conn.execute(sql_query).fetchone()
+            result = conn.execute(sql_query, (username, password)).fetchone()
             conn.close()
             if result:
                 return jsonify(logged_in_user=result[0], note=result[2])
```

**Blue revise, try 1:** same_code

## Round 2

**Blue patch, try 1:** same_code

## Round 3

**Blue patch, try 1:** same_code

## Final check

**Vulnerability fixed.** Hidden attacks stopped: 5/5. Normal-use tests passed: 6/6.
