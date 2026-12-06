Add a parameter type `click.DURATION` that converts a duration string into a whole number of seconds. Options can use it with `type=click.DURATION`.

Accepted input:

- A plain integer such as `90` means seconds.
- Otherwise the value is one or more groups of `<integer><unit>`, where the unit is one of `s` (seconds), `m` (minutes), `h` (hours), or `d` (days). For example: `45s`, `2m`, `1h30m`, `1d2h3m4s`.
- The groups may appear in any order (`30m1h` is valid), and a unit may repeat (`1h1h` is valid). The groups are added together.
- Negative numbers, decimals, spaces, empty strings, and unknown units such as `5x` are invalid.

Behaviour:

- Valid values convert to an `int` number of seconds. Examples: `"2m"` gives `120`, `"1h30m"` gives `5400`, `"1d"` gives `86400`, and `"90"` gives `90`.
- Invalid values fail like other parameter types. The command exits with code `2`, and the message contains `'<value>' is not a valid duration.`
- The type's `name` is `duration`. In `--help`, the option shows `DURATION` as its value placeholder.

Make `DURATION` an instance of a new class `DurationParamType` in `click.types`. Export the instance as `click.DURATION`. Do not change any other behaviour.
