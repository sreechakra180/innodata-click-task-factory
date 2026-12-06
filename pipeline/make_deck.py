"""Builds solution_deck.pdf (16:9 slides) for the Innodata Track 1 submission."""

from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

OUT = Path(__file__).resolve().parent.parent / "solution_deck.pdf"
PAGE = (13.333 * inch, 7.5 * inch)
NAVY = colors.HexColor("#1F2A44")
TEAL = colors.HexColor("#0F766E")
LIGHT = colors.HexColor("#F1F5F9")

title = ParagraphStyle("t", fontName="Helvetica-Bold", fontSize=34, leading=40, textColor=NAVY, spaceAfter=18)
sub = ParagraphStyle("s", fontName="Helvetica", fontSize=18, leading=24, textColor=TEAL, spaceAfter=14)
body = ParagraphStyle("b", fontName="Helvetica", fontSize=17, leading=24, textColor=colors.black, spaceAfter=8)
bullet = ParagraphStyle("bl", parent=body, leftIndent=18, bulletIndent=4)
small = ParagraphStyle("sm", fontName="Helvetica", fontSize=13, leading=17, textColor=colors.HexColor("#475569"))
cell = ParagraphStyle("c", fontName="Helvetica", fontSize=13, leading=16)
cellh = ParagraphStyle("ch", fontName="Helvetica-Bold", fontSize=13, leading=16, textColor=colors.white)


def bullets(items):
    return [Paragraph(item, bullet, bulletText="•") for item in items]


def table(rows, widths):
    data = [[Paragraph(c, cellh if i == 0 else cell) for c in row] for i, row in enumerate(rows)]
    t = Table(data, colWidths=widths, repeatRows=1)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), NAVY),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, LIGHT]),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#CBD5E1")),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ]))
    return t


def slide(*flowables):
    return [*flowables, PageBreak()]


story = []

# 1. Title
story += [Spacer(1, 1.2 * inch),
          Paragraph("Click Coding Task Factory", title),
          Paragraph("Innodata AI Hackathon · Track 1: Coding Task Factory", sub),
          Spacer(1, 0.3 * inch),
          Paragraph("Repository: github.com/sreechakra180/innodata-click-task-factory", body),
          Paragraph("Base: pallets/click tag 8.5.1 · Harbor 0.25.x task packages", small),
          PageBreak()]

# 2. Problem
story += slide(
    Paragraph("The problem", title),
    *bullets([
        "Hand-writing feature tasks does not scale, and each one needs correct tests.",
        "Every task must follow Harbor's package layout and start from a real, passing commit.",
        "A task is only useful if the tests decide whether it is correct, not a person or an LLM.",
    ]))

# 3. Approach
story += slide(
    Paragraph("Approach: the test runs decide", title),
    *bullets([
        "<b>Spec</b>: instruction.md, feature tests, and a reference patch for one feature.",
        "<b>Build</b>: write a Harbor task folder (Dockerfile, test.sh, solve.sh, task.toml with base_commit).",
        "<b>Validate</b>: run the real pytest suite before and after the patch, then apply the gates.",
        "<b>Report</b>: one table row per task, with a pass/fail result for each gate.",
        "No LLM is called by the pipeline. Rejection is automatic when a gate fails.",
    ]))

# 4. Base repository
story += slide(
    Paragraph("Base repository and commit", title),
    *bullets([
        "pallets/click, tag <b>8.5.1</b>, commit <b>cf19179e8e2fd54c601378cec9e0d21bb12b6fb1</b>.",
        "Existing suite at base: <b>2356 passed</b>, 102 skipped, 1 xfailed (the repo's own pytest run).",
        "Containers clone with <i>--depth 1</i> at the tag, so later upstream history is not visible.",
        "Novelty checked against origin/main: none of the five new names exists upstream.",
    ]))

# 5. Five tasks
story += slide(
    Paragraph("Five validated feature tasks", title),
    table([
        ["Task", "New behaviour", "Module", "Feature tests"],
        ["click-filesize", "click.format_filesize(bytes, binary)", "utils.py", "16"],
        ["click-duration", "click.DURATION type: 1h30m to seconds", "types.py", "19"],
        ["click-mutex-options", "Option(mutually_exclusive=[...]) constraint", "core.py", "9"],
        ["click-usage-hint", "UsageError(hint=...) output line", "exceptions.py", "6"],
        ["click-result-lines", "Result.stdout_lines / stderr_lines", "testing.py", "9"],
    ], [2.6 * inch, 5.1 * inch, 2.0 * inch, 1.6 * inch]))

# 6. Gates and results
story += slide(
    Paragraph("Validation results (local gates)", title),
    table([
        ["Task", "Sim nop", "Sim oracle", "Flake", "Mutation killed", "Symbols", "Result"],
        ["click-filesize", "0.0", "1.0", "pass", "13 / 14", "pass", "ACCEPTED"],
        ["click-duration", "0.0", "1.0", "pass", "7 / 9", "pass", "ACCEPTED"],
        ["click-mutex-options", "0.0", "1.0", "pass", "7 / 8", "pass", "ACCEPTED"],
        ["click-usage-hint", "0.0", "1.0", "pass", "6 / 6", "pass", "ACCEPTED"],
        ["click-result-lines", "0.0", "1.0", "pass", "6 / 6", "pass", "ACCEPTED"],
    ], [2.4 * inch, 1.2 * inch, 1.5 * inch, 1.1 * inch, 2.0 * inch, 1.3 * inch, 2.3 * inch]),
    Spacer(1, 14),
    Paragraph("Live Harbor in Docker: nop 0.0 and oracle 1.0 for all five tasks. Harbor lint: only the accepted shared-verifier note.", small),
)

# 7. Reward and grading
story += slide(
    Paragraph("Reward and grading", title),
    *bullets([
        "Any regression test (pass_to_pass) that fails: reward <b>0.0</b>.",
        "Otherwise: share of feature tests (fail_to_pass) passing; <b>1.0</b> when all pass.",
        "Oracle applies the reference patch; nop leaves the repo untouched. Expected: 1.0 and 0.0.",
        "Verifier rewrites /logs/verifier/reward.txt on every run, so the agent cannot set its score.",
    ]))

# 8. Limits
story += slide(
    Paragraph("Limits and what is not done yet", title),
    *bullets([
        "<b>Live Harbor runs done</b>: nop 0.0 and oracle 1.0 for all five tasks in Docker Desktop (Harbor 0.25.0).",
        "Feature specs were written in-session; the pipeline does not generate them with an LLM.",
        "No independent-solver check (a fresh agent solving from instruction.md only).",
        "Test lists were rebuilt from Linux Docker runs after a Windows-only test was found in the first list.",
        "Mutants are mechanical; LLM-written wrong implementations are not included.",
        "result-lines and usage-hint are small features; reviewers may judge them lighter.",
        "Hidden feature tests are visible in the public repo; the agent only sees instruction.md.",
    ]))

# 9. How to run
story += slide(
    Paragraph("How to run", title),
    Paragraph("git clone https://github.com/sreechakra180/innodata-click-task-factory", small),
    Paragraph("cd innodata-click-task-factory &amp;&amp; (see README.md for the setup commands)", small),
    Spacer(1, 10),
    *bullets([
        "Setup: clone pallets/click at 8.5.1 into click-base, create .venv, install click, pytest, harbor 0.25.*.",
        "Run: <b>python pipeline/factory.py all</b> builds, validates, and writes reports/validation.md.",
        "Live check (needs Docker): <b>harbor run -p tasks/click-&lt;id&gt; -a nop</b> and <b>-a oracle</b>.",
    ]))


def footer(canvas, doc):
    canvas.saveState()
    canvas.setFont("Helvetica", 10)
    canvas.setFillColor(colors.HexColor("#64748B"))
    canvas.drawRightString(PAGE[0] - 0.5 * inch, 0.3 * inch, f"Click Coding Task Factory · {doc.page}")
    canvas.restoreState()


doc = SimpleDocTemplate(str(OUT), pagesize=PAGE, leftMargin=0.7 * inch, rightMargin=0.7 * inch,
                        topMargin=0.6 * inch, bottomMargin=0.6 * inch,
                        title="Click Coding Task Factory", author="Innodata Hackathon Team")
doc.build(story[:-1] if isinstance(story[-1], PageBreak) else story, onFirstPage=footer, onLaterPages=footer)
print(f"wrote {OUT}")
