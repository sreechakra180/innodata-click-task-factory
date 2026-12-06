import pytest

import click
from click.testing import CliRunner


@pytest.mark.parametrize(
    ("num_bytes", "expected"),
    [
        (0, "0 B"),
        (999, "999 B"),
        (1000, "1 KB"),
        (1500, "1.5 KB"),
        (2048, "2 KB"),
        (2_500_000, "2.5 MB"),
        (10**15, "1 PB"),
        (10**18, "1000 PB"),
    ],
)
def test_decimal_units(num_bytes, expected):
    assert click.format_filesize(num_bytes) == expected


@pytest.mark.parametrize(
    ("num_bytes", "expected"),
    [
        (1023, "1023 B"),
        (1024, "1 KiB"),
        (1536, "1.5 KiB"),
        (1048576, "1 MiB"),
    ],
)
def test_binary_units(num_bytes, expected):
    assert click.format_filesize(num_bytes, binary=True) == expected


def test_default_is_decimal():
    assert click.format_filesize(1536) == "1.5 KB"


def test_negative_count_is_rejected():
    with pytest.raises(ValueError):
        click.format_filesize(-1)


def test_exported_at_top_level():
    from click.utils import format_filesize

    assert click.format_filesize is format_filesize


def test_used_in_command_output():
    @click.command()
    @click.argument("size", type=int)
    def cli(size):
        click.echo(click.format_filesize(size, binary=True))

    result = CliRunner().invoke(cli, ["2048"])
    assert result.exit_code == 0
    assert result.output == "2 KiB\n"
