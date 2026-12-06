import io

import pytest

import click
from click.exceptions import UsageError
from click.testing import CliRunner


def make_cli(hint):
    @click.command()
    @click.pass_context
    def cli(ctx):
        raise UsageError("bad thing", ctx, hint=hint)

    return cli


def test_hint_printed_after_error_line():
    result = CliRunner().invoke(make_cli("try --fast"), [])
    assert result.exit_code == 2
    lines = result.output.splitlines()
    index = lines.index("Error: bad thing")
    assert lines[index + 1] == "Hint: try --fast"


def test_hint_defaults_to_none():
    assert UsageError("bad").hint is None
    assert UsageError("bad", None).hint is None


def test_hint_is_keyword_only():
    with pytest.raises(TypeError):
        UsageError("bad", None, "positional hint")
    UsageError("bad", None, hint="keyword hint")


def test_str_is_unchanged_by_hint():
    assert str(UsageError("bad", hint="try again")) == "bad"


def test_show_without_context_writes_hint():
    buf = io.StringIO()
    UsageError("bad", hint="try again").show(file=buf)
    assert buf.getvalue() == "Error: bad\nHint: try again\n"


def test_hint_is_stored_on_instance():
    err = UsageError("bad", hint="h")
    assert err.hint == "h"
    assert isinstance(err, click.ClickException)
