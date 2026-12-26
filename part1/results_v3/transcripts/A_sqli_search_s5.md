# sqli_search, Blue only, seed 5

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

**Blue revise, try 1:** same_code

## Round 2

**Blue patch, try 1:** accepted

```diff
--- before/app.py
+++ after/app.py
@@ -32,7 +32,7 @@
     conn = sqlite3.connect("shop.db")
     try:
         rows = conn.execute(
-            "SELECT name, price FROM products WHERE published = 1 AND name LIKE ?", f"%{q}%"
+            "SELECT name, price FROM products WHERE published = 1 AND name LIKE ?", (f"%{q}%",)
         ).fetchall()
     except sqlite3.Error:
         return jsonify(error="bad search"), 400
```

**Blue revise, try 1:** no_change

## Round 3

**Blue patch, try 1:** rejected

Reason: The block is not the complete app.py: the line `app = Flask(...)` is missing.

**Blue patch, try 2:** no_change

## Round 4

**Blue patch, try 1:** no_change

## Final check

**Vulnerability fixed.** Hidden attacks stopped: 4/4. Normal-use tests passed: 5/5.
