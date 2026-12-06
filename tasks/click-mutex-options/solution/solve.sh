#!/bin/bash
set -e
cd /app
git apply <<'PATCH'
diff --git a/src/click/core.py b/src/click/core.py
index e4b6b57..247a120 100644
--- a/src/click/core.py
+++ b/src/click/core.py
@@ -1384,6 +1384,8 @@ class Command:
             if value is UNSET:
                 ctx.params[name] = None
 
+        self._check_mutually_exclusive(ctx)
+
         if args and not ctx.allow_extra_args and not ctx.resilient_parsing:
             ctx.fail(
                 ngettext(
@@ -1397,6 +1399,40 @@ class Command:
         ctx._opt_prefixes.update(parser._opt_prefixes)
         return args
 
+    def _check_mutually_exclusive(self, ctx: Context) -> None:
+        """Fail if two mutually exclusive options were both given on the command line.
+
+        Either option may declare the constraint with ``mutually_exclusive=[...]``,
+        and the conflict applies in both directions. Defaults, environment
+        variables, and default maps do not count as given.
+        """
+        if ctx.resilient_parsing:
+            return
+
+        given = [
+            param
+            for param in self.get_params(ctx)
+            if isinstance(param, Option)
+            and ctx.get_parameter_source(param.name) is ParameterSource.COMMANDLINE
+        ]
+
+        for first in given:
+            for second in given:
+                if first is second:
+                    continue
+
+                if second.name in first.mutually_exclusive or (
+                    first.name in second.mutually_exclusive
+                ):
+                    ctx.fail(
+                        _(
+                            "Illegal usage: {first!r} is mutually exclusive with {second!r}."
+                        ).format(
+                            first=max(first.opts, key=len),
+                            second=max(second.opts, key=len),
+                        )
+                    )
+
     def invoke(self, ctx: Context) -> t.Any:
         """Given a context, this invokes the attached callback (if it exists)
         in the right way.
@@ -2999,6 +3035,7 @@ class Option(Parameter):
         show_choices: bool = True,
         show_envvar: bool = False,
         deprecated: bool | str = False,
+        mutually_exclusive: cabc.Iterable[str] | None = None,
         **attrs: t.Any,
     ) -> None:
         super().__init__(
@@ -3053,6 +3090,7 @@ class Option(Parameter):
         self.show_default = show_default
         self.show_choices = show_choices
         self.show_envvar = show_envvar
+        self.mutually_exclusive = tuple(mutually_exclusive or ())
 
         # Phase 5: validate. Raises on illegal kwarg combinations.
         self._validate(prompt, deprecated)
PATCH
