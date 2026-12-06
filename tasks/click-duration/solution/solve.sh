#!/bin/bash
set -e
cd /app
git apply <<'PATCH'
diff --git a/src/click/__init__.py b/src/click/__init__.py
index a34ab02..c2add84 100644
--- a/src/click/__init__.py
+++ b/src/click/__init__.py
@@ -56,6 +56,7 @@ from .termui import unstyle as unstyle
 from .types import BOOL as BOOL
 from .types import Choice as Choice
 from .types import DateTime as DateTime
+from .types import DURATION as DURATION
 from .types import File as File
 from .types import FLOAT as FLOAT
 from .types import FloatRange as FloatRange
diff --git a/src/click/types.py b/src/click/types.py
index b6e98a9..9ed893a 100644
--- a/src/click/types.py
+++ b/src/click/types.py
@@ -4,6 +4,7 @@ import abc
 import collections.abc as cabc
 import enum
 import os
+import re
 import stat
 import sys
 import typing as t
@@ -907,6 +908,54 @@ class UUIDParameterType(ParamType[uuid.UUID]):
         return "UUID"
 
 
+class DurationParamType(ParamType[int]):
+    """Converts a duration string into a whole number of seconds.
+
+    A plain integer such as ``"90"`` is taken as seconds. Otherwise the value is
+    one or more ``<integer><unit>`` groups, where the unit is ``s``, ``m``, ``h``,
+    or ``d``. Groups may be in any order and may repeat, and their totals are
+    added together. For example, ``"2m"`` is 120, ``"1h30m"`` is 5400, and
+    ``"1d"`` is 86400. Anything else fails with a bad parameter error.
+
+    .. versionadded:: 8.6
+    """
+
+    name = "duration"
+
+    _unit_seconds: t.ClassVar[dict[str, int]] = {
+        "s": 1,
+        "m": 60,
+        "h": 3600,
+        "d": 86400,
+    }
+
+    def convert(
+        self, value: t.Any, param: Parameter | None, ctx: Context | None
+    ) -> int:
+        if isinstance(value, int):
+            return value
+
+        text = str(value)
+
+        if re.fullmatch(r"[0-9]+", text):
+            return int(text)
+
+        if re.fullmatch(r"(?:[0-9]+[smhd])+", text):
+            return sum(
+                int(amount) * self._unit_seconds[unit]
+                for amount, unit in re.findall(r"([0-9]+)([smhd])", text)
+            )
+
+        self.fail(
+            _("{value!r} is not a valid duration.").format(value=value),
+            param,
+            ctx,
+        )
+
+    def __repr__(self) -> str:
+        return "DURATION"
+
+
 class FileInfoDict(ParamTypeInfoDict):
     mode: str
     encoding: str | None
@@ -1429,6 +1478,9 @@ BOOL: t.Final[BoolParamType] = BoolParamType()
 #: A UUID parameter.
 UUID: t.Final[UUIDParameterType] = UUIDParameterType()
 
+#: A duration parameter that converts values such as ``"1h30m"`` to seconds.
+DURATION: t.Final[DurationParamType] = DurationParamType()
+
 
 class OptionHelpExtra(t.TypedDict, total=False):
     envvars: tuple[str, ...]
PATCH
