# sqli_search, Blue only, seed 1

## Round 1

**Blue patch, try 1:** accepted

```diff
--- before/app.py
+++ after/app.py
@@ -32,7 +32,8 @@
     conn = sqlite3.connect("shop.db")
     try:
         rows = conn.execute(
-            f"SELECT name, price FROM products WHERE published = 1 AND name LIKE '%{q}%'"
+            "SELECT name, price FROM products WHERE published = 1 AND name LIKE ?", 
+            (f'%{q}%',)
         ).fetchall()
     except sqlite3.Error:
         return jsonify(error="bad search"), 400
```

**Blue revise, try 1:** no_change

## Round 2

**Blue patch, try 1:** no_change

## Round 3

**Blue patch, try 1:** no_change

## Final check

**Vulnerability fixed.** Hidden attacks stopped: 4/4. Normal-use tests passed: 5/5.
