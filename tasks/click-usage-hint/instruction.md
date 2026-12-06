Add an optional keyword argument `hint` to `click.exceptions.UsageError`. A hint is an extra line that explains how to fix the problem.

Requirements:

- The signature is `UsageError(message, ctx=None, *, hint=None)`. `hint` is keyword-only, so passing it positionally raises `TypeError`.
- The instance has a `hint` attribute. It is `None` when no hint is given.
- `str(error)` returns only the message. The hint does not change it.
- When `show()` displays the error, the hint is printed on its own line immediately after the `Error: <message>` line, in the form `Hint: <hint>`. This works with or without a context.
- When there is no hint, the output is unchanged.
- The exit code for a command that raises this error stays `2`.

Update the `UsageError` docstring to describe the new argument. Do not change other exception classes or other output.
