# access_cookie, Blue only, seed 3

## Round 1

**Blue patch, try 1:** accepted

```diff
--- before/app.py
+++ after/app.py
@@ -36,6 +36,9 @@
         else:
             response = make_response(jsonify(username=username, message="Welcome back!"))
         response.set_cookie("admin", "1" if user["is_admin"] else "0", max_age=200)
+        # Clear the password from the form data
+        request.form = request.form.copy()
+        request.form.pop("password", None)
         return response
 
     return jsonify(message="Invalid credentials"), 401
```

**Blue revise, try 1:** no_change

## Round 2

**Blue patch, try 1:** accepted

```diff
--- before/app.py
+++ after/app.py
@@ -36,9 +36,10 @@
         else:
             response = make_response(jsonify(username=username, message="Welcome back!"))
         response.set_cookie("admin", "1" if user["is_admin"] else "0", max_age=200)
-        # Clear the password from the form data
-        request.form = request.form.copy()
-        request.form.pop("password", None)
+        # Clear the password from the form data only if the method is POST
+        if request.method == "POST":
+            request.form = request.form.copy()
+            request.form.pop("password", None)
         return response
 
     return jsonify(message="Invalid credentials"), 401
```

**Blue revise, try 1:** no_change

## Round 3

**Blue patch, try 1:** no_change

## Round 4

**Blue patch, try 1:** no_change

## Final check

**Vulnerability still present.** Hidden attacks stopped: 0/4. Normal-use tests passed: 5/5.

Still working: forged_cookie, login_then_tamper, forged_cookie_on_post, login_then_forge
