Add a public helper function `click.format_filesize(num_bytes, binary=False)` that turns a byte count into a short, human-readable string.

Requirements:

- The function is available as `click.format_filesize`.
- `num_bytes` is an integer number of bytes. A negative value raises `ValueError`.
- By default, use base 1000 with the units `B`, `KB`, `MB`, `GB`, `TB`, and `PB`.
- When `binary=True`, use base 1024 with the units `B`, `KiB`, `MiB`, `GiB`, `TiB`, and `PiB`.
- Counts below the base are shown in bytes with no decimals, for example `999 B` or `1023 B` (binary).
- Larger counts are shown with one decimal place. Drop a trailing `.0`, so `1000` gives `1 KB`, and `1500` gives `1.5 KB`.
- The largest unit is `PB` (or `PiB`). Larger values keep growing in that unit, so `10**18` gives `1000 PB`.
- Separate the number and the unit with one space. Return a `str`.

Examples:

- `click.format_filesize(0)` returns `0 B`.
- `click.format_filesize(2_500_000)` returns `2.5 MB`.
- `click.format_filesize(1536, binary=True)` returns `1.5 KiB`.
- `click.format_filesize(1048576, binary=True)` returns `1 MiB`.

Add the function to the existing `click.utils` module and export it from the top-level `click` package. Do not change any other behaviour.
