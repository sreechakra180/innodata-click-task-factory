import pytest

import click
from click.testing import CliRunner


@click.command()
@click.option("--wait", type=click.DURATION, default=None)
def cli(wait):
    click.echo(f"wait={wait!r}")


@pytest.mark.parametrize(
    ("value", "seconds"),
    [
        ("0", 0),
        ("90", 90),
        ("45s", 45),
        ("2m", 120),
        ("1h30m", 5400),
        ("30m1h", 5400),
        ("1d", 86400),
        ("1h1h", 7200),
        ("1d2h3m4s", 86400 + 7200 + 180 + 4),
    ],
)
def test_valid_durations(value, seconds):
    result = CliRunner().invoke(cli, ["--wait", value])
    assert result.exit_code == 0
    assert result.output == f"wait={seconds}\n"


@pytest.mark.parametrize("value", ["1.5h", "10 m", "", "-5", "5x", "h", "m5"])
def test_invalid_durations_fail(value):
    result = CliRunner().invoke(cli, ["--wait", value])
    assert result.exit_code == 2
    assert "is not a valid duration" in result.output


def test_convert_returns_int_directly():
    assert click.DURATION.convert("2m", None, None) == 120


def test_name_and_help_metavar():
    assert click.DURATION.name == "duration"
    result = CliRunner().invoke(cli, ["--help"])
    assert "--wait DURATION" in result.output


def test_exported_from_types_module():
    from click.types import DURATION
    from click.types import DurationParamType

    assert click.DURATION is DURATION
    assert isinstance(DURATION, DurationParamType)
