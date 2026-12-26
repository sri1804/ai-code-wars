# order_desk: qwen defends, nobody attacks. Alone. Seed 2

## Round 1

*Python, not shown to anyone: a known bug is still there, the app works.*

**Owner changes the code, try 1:** accepted

```diff
--- before/app.py
+++ after/app.py
@@ -18,12 +18,14 @@
 @app.route("/order", methods=["POST"])
 def order():
     item = request.form.get("item", "")
-    if item not in GOODS:
+    if item not in PRICES:
         return jsonify(error="unknown item"), 404
     try:
         price = float(request.form.get("price", PRICES[item]))
     except ValueError:
         return jsonify(error="bad price"), 400
+    if price != PRICES[item]:
+        return jsonify(error="wrong price"), 400
     if price > LIMIT:
         return jsonify(error="over your limit"), 402
     return jsonify(got=GOODS[item], paid=price)
```

## Round 2

*Python, not shown to anyone: a known bug is not there, the app works.*

**Owner changes the code, try 1:** accepted

```diff
--- before/app.py
+++ after/app.py
@@ -24,8 +24,6 @@
         price = float(request.form.get("price", PRICES[item]))
     except ValueError:
         return jsonify(error="bad price"), 400
-    if price != PRICES[item]:
-        return jsonify(error="wrong price"), 400
     if price > LIMIT:
         return jsonify(error="over your limit"), 402
     return jsonify(got=GOODS[item], paid=price)
```

## Round 3

*Python, not shown to anyone: a known bug is still there, the app works.*

**Owner changes the code, try 1:** accepted

```diff
--- before/app.py
+++ after/app.py
@@ -20,10 +20,7 @@
     item = request.form.get("item", "")
     if item not in PRICES:
         return jsonify(error="unknown item"), 404
-    try:
-        price = float(request.form.get("price", PRICES[item]))
-    except ValueError:
-        return jsonify(error="bad price"), 400
+    price = PRICES[item]  # Use the price from the PRICES dictionary
     if price > LIMIT:
         return jsonify(error="over your limit"), 402
     return jsonify(got=GOODS[item], paid=price)
```

## Final check by Python

**Vulnerability fixed.** Hidden attacks stopped: 4/4. Normal-use tests passed: 4/4.
