#!/bin/bash
set -e
cd /app
git apply <<'PATCH'
diff --git a/src/click/__init__.py b/src/click/__init__.py
index a34ab02..8a5bced 100644
--- a/src/click/__init__.py
+++ b/src/click/__init__.py
@@ -69,6 +69,7 @@ from .types import UNPROCESSED as UNPROCESSED
 from .types import UUID as UUID
 from .utils import echo as echo
 from .utils import format_filename as format_filename
+from .utils import format_filesize as format_filesize
 from .utils import get_app_dir as get_app_dir
 from .utils import open_file as open_file
 
diff --git a/src/click/utils.py b/src/click/utils.py
index 617ff5e..a8e5fd3 100644
--- a/src/click/utils.py
+++ b/src/click/utils.py
@@ -469,6 +469,50 @@ def format_filename(
     return filename
 
 
+_FILESIZE_DECIMAL_UNITS = ("B", "KB", "MB", "GB", "TB", "PB")
+_FILESIZE_BINARY_UNITS = ("B", "KiB", "MiB", "GiB", "TiB", "PiB")
+
+
+def format_filesize(num_bytes: int, binary: bool = False) -> str:
+    """Format a byte count as a short human-readable string.
+
+    By default the base is 1000 and the units are ``KB``, ``MB``, and so on.
+    With ``binary=True`` the base is 1024 and the units are ``KiB``, ``MiB``,
+    and so on. Values are shown with one decimal place, and a trailing ``.0``
+    is dropped, so ``1500`` becomes ``"1.5 KB"`` and ``1000`` becomes
+    ``"1 KB"``. Counts below the base are shown in bytes, such as ``"999 B"``.
+    The largest unit is ``PB``, so larger values keep growing in ``PB``.
+
+    :param num_bytes: the number of bytes. Must not be negative.
+    :param binary: use base 1024 units instead of base 1000.
+    :raises ValueError: if ``num_bytes`` is negative.
+
+    .. versionadded:: 8.6
+    """
+    if num_bytes < 0:
+        raise ValueError("num_bytes must not be negative")
+
+    base = 1024 if binary else 1000
+    units = _FILESIZE_BINARY_UNITS if binary else _FILESIZE_DECIMAL_UNITS
+
+    if num_bytes < base:
+        return f"{num_bytes} B"
+
+    value = float(num_bytes)
+    index = 0
+
+    while value >= base and index < len(units) - 1:
+        value /= base
+        index += 1
+
+    text = f"{value:.1f}"
+
+    if text.endswith(".0"):
+        text = text[:-2]
+
+    return f"{text} {units[index]}"
+
+
 def get_app_dir(app_name: str, roaming: bool = True, force_posix: bool = False) -> str:
     r"""Returns the config folder for the application.  The default behavior
     is to return whatever is most appropriate for the operating system.
PATCH
