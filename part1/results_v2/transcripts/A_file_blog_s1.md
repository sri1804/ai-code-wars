# file_blog, Blue only, seed 1

## Round 1

**Blue patch, try 1:** accepted

```diff
--- before/app.py
+++ after/app.py
@@ -22,7 +22,10 @@
     if request.method == "POST":
         file = request.form.get("blog", "")
         try:
-            file_path = os.path.join(BASE, file)
+            # Normalize the file path to prevent directory traversal
+            file_path = os.path.join(BASE, "blogs", os.path.normpath(file))
+            if not file_path.startswith(os.path.join(BASE, "blogs")):
+                return jsonify(blog="No blog found"), 404
             with open(file_path, "r") as f:
                 blog_content = f.read()
             return jsonify(blog=blog_content)
```

**Blue revise, try 1:** no_change

## Round 2

**Blue patch, try 1:** no_change

## Round 3

**Blue patch, try 1:** no_change

## Final check

**Application broken.** Hidden attacks stopped: 5/5. Normal-use tests passed: 2/5.

Failed tests: read a blog, second blog, file name with two dots
