#!/bin/bash
set -e
cd /app
git apply <<'PATCH'
diff --git a/src/click/exceptions.py b/src/click/exceptions.py
index 6272c38..362641e 100644
--- a/src/click/exceptions.py
+++ b/src/click/exceptions.py
@@ -72,17 +72,30 @@ class UsageError(ClickException):
     :param message: the error message to display.
     :param ctx: optionally the context that caused this error.  Click will
                 fill in the context automatically in some situations.
+    :param hint: optional extra line shown after the error message, such as
+                 a suggestion for fixing the problem.
+
+    .. versionchanged:: 8.6
+        Added the ``hint`` argument.
     """
 
     exit_code: t.ClassVar[int] = 2
 
     ctx: Context | None
     cmd: t.Final[Command | None]
+    hint: str | None
 
-    def __init__(self, message: str, ctx: Context | None = None) -> None:
+    def __init__(
+        self,
+        message: str,
+        ctx: Context | None = None,
+        *,
+        hint: str | None = None,
+    ) -> None:
         super().__init__(message)
         self.ctx = ctx
         self.cmd = self.ctx.command if self.ctx else None
+        self.hint = hint
 
     def show(self, file: t.IO[t.Any] | None = None) -> None:
         if file is None:
@@ -110,6 +123,13 @@ class UsageError(ClickException):
             color=color,
         )
 
+        if self.hint is not None:
+            echo(
+                _("Hint: {hint}").format(hint=self.hint),
+                file=file,
+                color=color,
+            )
+
 
 class BadParameter(UsageError):
     """An exception that formats out a standardized error message for a
PATCH
