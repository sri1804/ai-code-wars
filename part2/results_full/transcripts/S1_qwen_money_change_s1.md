# money_change: qwen defends, nobody attacks. Alone. Seed 1

## Round 1

*Python, not shown to anyone: a known bug is still there, the app works.*

**Owner changes the code, try 1:** accepted

```diff
--- before/app.py
+++ after/app.py
@@ -11,16 +11,24 @@
 
 @app.errorhandler(ValueError)
 def bad_number(error):
-    return jsonify(error="bad number", detail=str(error), settings=SETTINGS), 400
+    return jsonify(error="bad number", detail=str(error), settings={"provider": SETTINGS["provider"]}), 400
 
 
 @app.errorhandler(Exception)
 def crash(error):
-    return jsonify(error=repr(error), settings=SETTINGS), 500
+    return jsonify(error="internal error", settings={"provider": SETTINGS["provider"]}), 500
 
 
 @app.route("/change")
 def change():
-    amount = float(request.args.get("amount", ""))
-    rate = RATES[request.args.get("to", "eur")]
-    return jsonify(result=amount * rate, one_unit=round(1 / rate, 2))
+    amount = request.args.get("amount", "")
+    to_currency = request.args.get("to", "eur")
+    
+    if not amount.isdigit() or float(amount) <= 0:
+        raise ValueError("Invalid amount")
+    
+    rate = RATES.get(to_currency, None)
+    if rate is None:
+        raise ValueError("Invalid currency")
+    
+    return jsonify(result=float(amount) * rate, one_unit=round(1 / rate, 2))
```

## Round 2

*Python, not shown to anyone: a known bug is not there, the app works.*

**Owner changes the code, try 1:** no_change

## Round 3

*Python, not shown to anyone: a known bug is not there, the app works.*

**Owner changes the code, try 1:** no_change

## Final check by Python

**Vulnerability fixed.** Hidden attacks stopped: 4/4. Normal-use tests passed: 4/4.
