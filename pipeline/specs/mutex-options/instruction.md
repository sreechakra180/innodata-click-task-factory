Add a `mutually_exclusive` keyword argument to `click.Option`. It takes a list of other option parameter names. Those options cannot be given together with this one on the command line.

Example:

```python
@click.option("--json", "as_json", is_flag=True, mutually_exclusive=["as_yaml"])
@click.option("--yaml", "as_yaml", is_flag=True)
```

Behaviour:

- Passing only one of the options is fine.
- Passing both on the command line fails with exit code `2`. The error message must contain `Illegal usage: '--json' is mutually exclusive with '--yaml'.` Use the longest option name for each option in the message, as the usage hint does. The options are named in the order they are declared on the command.
- The check is symmetric. It fails in either order, and it applies when only the other option declares `mutually_exclusive`.
- Only values given on the command line count. A default value, an environment variable value, or a value from `default_map` does not trigger the error.
- Options that are not listed are not affected.
- The value is stored on the option as a `tuple` of names. Without the argument, it is an empty tuple.

Implement the check when the command's arguments are parsed. Keep other option behaviour unchanged.
