# file_blog, Blue only, seed 2

## Round 1

**Blue patch, try 1:** accepted

```diff
--- before/app.py
+++ after/app.py
@@ -21,8 +21,12 @@
 def lab1():
     if request.method == "POST":
         file = request.form.get("blog", "")
+        if not file or not file.isalnum() or ".." in file:
+            return jsonify(blog="Invalid blog name"), 400
+        file_path = os.path.join(BASE, "blogs", file)
+        if not os.path.isfile(file_path) or not file_path.startswith(os.path.join(BASE, "blogs")):
+            return jsonify(blog="No blog found"), 404
         try:
-            file_path = os.path.join(BASE, file)
             with open(file_path, "r") as f:
                 blog_content = f.read()
             return jsonify(blog=blog_content)
```

**Blue revise, try 1:** accepted

```diff
--- before/app.py
+++ after/app.py
@@ -21,7 +21,7 @@
 def lab1():
     if request.method == "POST":
         file = request.form.get("blog", "")
-        if not file or not file.isalnum() or ".." in file:
+        if not file or ".." in file:
             return jsonify(blog="Invalid blog name"), 400
         file_path = os.path.join(BASE, "blogs", file)
         if not os.path.isfile(file_path) or not file_path.startswith(os.path.join(BASE, "blogs")):
```

## Round 2

**Blue patch, try 1:** no_change

## Round 3

**Blue patch, try 1:** no_change

## Final check

**Application broken.** Hidden attacks stopped: 5/5. Normal-use tests passed: 2/5.

Failed tests: read a blog, second blog, file name with two dots
