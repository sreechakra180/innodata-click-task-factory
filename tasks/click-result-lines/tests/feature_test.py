import click
from click.testing import CliRunner


@click.command()
@click.argument("text", default="")
def echo_cli(text):
    click.echo(text, nl=False)


@click.command()
def quiet():
    pass


@click.command()
def warn():
    click.echo("w1\nw2", err=True)
    click.echo("out", nl=False)


def test_lines_are_split():
    result = CliRunner().invoke(echo_cli, ["a\nb"])
    assert result.stdout_lines == ["a", "b"]


def test_trailing_newline_adds_no_empty_line():
    result = CliRunner().invoke(echo_cli, ["one\n"])
    assert result.stdout_lines == ["one"]


def test_blank_lines_are_kept():
    result = CliRunner().invoke(echo_cli, ["a\n\nb"])
    assert result.stdout_lines == ["a", "", "b"]


def test_empty_output_gives_empty_list():
    result = CliRunner().invoke(quiet, [])
    assert result.stdout_lines == []


def test_crlf_line_endings_are_stripped():
    result = CliRunner().invoke(echo_cli, ["x\r\ny"])
    assert result.stdout_lines == ["x", "y"]


def test_returns_a_list_of_strings():
    result = CliRunner().invoke(echo_cli, ["p\nq"])
    assert isinstance(result.stdout_lines, list)
    assert all(isinstance(line, str) for line in result.stdout_lines)


def test_stderr_lines_are_split():
    result = CliRunner().invoke(warn, [])
    assert result.stderr_lines == ["w1", "w2"]


def test_stderr_lines_empty_when_nothing_written():
    result = CliRunner().invoke(quiet, [])
    assert result.stderr_lines == []


def test_stdout_and_stderr_lines_are_separate():
    result = CliRunner().invoke(warn, [])
    assert result.stdout_lines == ["out"]
    assert result.stderr_lines == ["w1", "w2"]
