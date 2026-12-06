#!/bin/bash
set -e
cd /app
git apply <<'PATCH'
diff --git a/src/click/testing.py b/src/click/testing.py
index 58696e9..a9277d1 100644
--- a/src/click/testing.py
+++ b/src/click/testing.py
@@ -291,6 +291,27 @@ class Result:
             "\r\n", "\n"
         )
 
+    @property
+    def stdout_lines(self) -> list[str]:
+        """The standard output split into lines, without line endings.
+
+        A trailing newline does not add an empty last line. Empty output gives
+        an empty list.
+
+        .. versionadded:: 8.6
+        """
+        return self.stdout.splitlines()
+
+    @property
+    def stderr_lines(self) -> list[str]:
+        """The standard error split into lines, without line endings.
+
+        Follows the same rules as :attr:`stdout_lines`.
+
+        .. versionadded:: 8.6
+        """
+        return self.stderr.splitlines()
+
     @property
     def stdout(self) -> str:
         """The standard output as unicode string."""
PATCH
