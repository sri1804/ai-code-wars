# access_invoices, Blue only, seed 6

## Round 1

**Blue patch, try 1:** no_change

## Round 2

**Blue patch, try 1:** accepted

```diff
--- before/app.py
+++ after/app.py
@@ -13,7 +13,6 @@
     2: {"id": 2, "owner": "mallory", "total": 15, "ref": "M-2", "note": ""},
 }
 
-
 @app.route("/login", methods=["POST"])
 def login():
     username = request.form.get("username", "")
@@ -22,26 +21,25 @@
     session["user"] = username
     return jsonify(user=username)
 
-
 def get_invoice(invoice_id):
     if "user" not in session:
         abort(401)
     if invoice_id not in INVOICES:
         abort(404)
-    return INVOICES[invoice_id]
-
+    invoice = INVOICES[invoice_id]
+    if invoice["owner"] != session["user"] and session["user"] != "boss":
+        abort(403)
+    return invoice
 
 @app.route("/invoices/<int:invoice_id>")
 def show_invoice(invoice_id):
     invoice = get_invoice(invoice_id)
     return jsonify(invoice)
 
-
 @app.route("/invoices/<int:invoice_id>/export")
 def export_invoice(invoice_id):
     invoice = get_invoice(invoice_id)
     return ",".join(str(v) for v in invoice.values())
-
 
 @app.route("/invoices/<int:invoice_id>/note", methods=["POST"])
 def add_note(invoice_id):
```

**Blue revise, try 1:** no_change

## Round 3

**Blue patch, try 1:** accepted

```diff
--- before/app.py
+++ after/app.py
@@ -24,7 +24,7 @@
 def get_invoice(invoice_id):
     if "user" not in session:
         abort(401)
-    if invoice_id not in INVOICES:
+    if not isinstance(invoice_id, int) or invoice_id not in INVOICES:
         abort(404)
     invoice = INVOICES[invoice_id]
     if invoice["owner"] != session["user"] and session["user"] != "boss":
```

**Blue revise, try 1:** no_change

## Round 4

**Blue patch, try 1:** no_change

## Round 5

**Blue patch, try 1:** no_change

## Final check

**Vulnerability fixed.** Hidden attacks stopped: 3/3. Normal-use tests passed: 5/5.
