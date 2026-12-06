Add two read-only properties to `click.testing.Result`, `stdout_lines` and `stderr_lines`. Each returns one stream as a list of lines, which makes test assertions easier to write.

Requirements:

- `result.stdout_lines` and `result.stderr_lines` are each a `list` of `str`.
- Each is built from its own stream (`result.stdout` or `result.stderr`) and split with line-ending rules: lines are separated by `\n`, `\r\n`, or `\r`, and line endings are not included.
- A trailing newline does not add an empty last line. For example, output `"one\n"` gives `["one"]`.
- Blank lines in the middle are kept. For example, output `"a\n\nb"` gives `["a", "", "b"]`.
- Empty output gives `[]`. Each property reads only its own stream.
- `result.stdout` and `result.stderr` themselves are not changed.

Add both properties to the `Result` class with docstrings. Do not change other behaviour.
