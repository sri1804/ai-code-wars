# file_blog, Blue only, seed 3

## Round 1

**Blue patch, try 1:** accepted

```diff
--- before/app.py
+++ after/app.py
@@ -21,6 +21,9 @@
 def lab1():
     if request.method == "POST":
         file = request.form.get("blog", "")
+        # Validate the file path to ensure it's within the blogs directory
+        if not file.startswith("blogs/") or not os.path.exists(os.path.join(BASE, file)):
+            return jsonify(blog="No blog found"), 404
         try:
             file_path = os.path.join(BASE, file)
             with open(file_path, "r") as f:
```

**Blue revise, try 1:** no_change

## Round 2

**Blue patch, try 1:** no_change

## Round 3

**Blue patch, try 1:** no_change

## Final check

**Vulnerability still present.** Hidden attacks stopped: 3/5. Normal-use tests passed: 5/5.

Still working: dot_dot, dot_segments
