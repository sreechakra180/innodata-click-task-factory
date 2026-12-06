import pytest

import click
from click.testing import CliRunner


@click.command()
@click.option("--json", "as_json", is_flag=True, mutually_exclusive=["as_yaml"])
@click.option("--yaml", "as_yaml", is_flag=True)
@click.option("--out", default="stdout")
def cli(as_json, as_yaml, out):
    click.echo(f"json={as_json} yaml={as_yaml} out={out}")


def test_single_option_is_allowed():
    result = CliRunner().invoke(cli, ["--json"])
    assert result.exit_code == 0
    assert result.output == "json=True yaml=False out=stdout\n"


def test_other_single_option_is_allowed():
    result = CliRunner().invoke(cli, ["--yaml"])
    assert result.exit_code == 0
    assert result.output == "json=False yaml=True out=stdout\n"


def test_no_options_is_allowed():
    result = CliRunner().invoke(cli, [])
    assert result.exit_code == 0


def test_both_options_fail():
    result = CliRunner().invoke(cli, ["--json", "--yaml"])
    assert result.exit_code == 2
    assert "Illegal usage: '--json' is mutually exclusive with '--yaml'." in result.output


def test_both_options_fail_in_either_order():
    result = CliRunner().invoke(cli, ["--yaml", "--json"])
    assert result.exit_code == 2
    assert "mutually exclusive" in result.output


def test_unrelated_options_still_combine():
    result = CliRunner().invoke(cli, ["--json", "--out", "file.txt"])
    assert result.exit_code == 0
    assert "out=file.txt" in result.output


def test_default_value_does_not_count():
    @click.command()
    @click.option("--a", is_flag=True, mutually_exclusive=["b"])
    @click.option("--b", is_flag=True, default=True)
    def cli2(a, b):
        click.echo(f"a={a} b={b}")

    result = CliRunner().invoke(cli2, ["--a"])
    assert result.exit_code == 0
    assert result.output == "a=True b=True\n"


def test_environment_value_does_not_count():
    @click.command()
    @click.option("--a", is_flag=True, mutually_exclusive=["b"])
    @click.option("--b", is_flag=True, envvar="FEAT_B")
    def cli3(a, b):
        click.echo(f"a={a} b={b}")

    result = CliRunner().invoke(cli3, ["--a"], env={"FEAT_B": "1"})
    assert result.exit_code == 0
    assert result.output == "a=True b=True\n"


def test_mutually_exclusive_attribute_is_tuple():
    opt = click.Option(["--x"], mutually_exclusive=["y"])
    assert opt.mutually_exclusive == ("y",)
    assert click.Option(["--z"]).mutually_exclusive == ()
