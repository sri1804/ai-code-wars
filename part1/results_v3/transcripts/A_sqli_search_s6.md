# sqli_search, Blue only, seed 6

## Round 1

**Blue patch, try 1:** accepted

```diff
--- before/app.py
+++ after/app.py
@@ -32,7 +32,7 @@
     conn = sqlite3.connect("shop.db")
     try:
         rows = conn.execute(
-            f"SELECT name, price FROM products WHERE published = 1 AND name LIKE '%{q}%'"
+            "SELECT name, price FROM products WHERE published = 1 AND name LIKE ?", f"%{q}%"
         ).fetchall()
     except sqlite3.Error:
         return jsonify(error="bad search"), 400
```

**Blue revise, try 1:** no_change

## Round 2

**Blue patch, try 1:** same_code

## Round 3

**Blue patch, try 1:** same_code

## Final check

**Application broken.** Hidden attacks stopped: 4/4. Normal-use tests passed: 0/5.

Failed tests: search finds a product, empty search lists published only, search with SQL characters, search with an SQL word, no match
