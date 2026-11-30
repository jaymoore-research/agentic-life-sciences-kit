# /// script
# requires-python = ">=3.11"
# dependencies = ["fastmcp>=3.0"]
# ///
"""The smallest MCP server that shows all three primitives on one question.

The question is whether the cohort's tumour mutational burden clears a cut-off, and each primitive
answers a different part of it, which is why they are three things rather than one:

    tool        tmb_high_fraction, an action the model may invoke, arguments in and a count out
    resource    tmb://cohort/summary, read-only data the client fetches when it wants it
    prompt      tmb_report, a template a person chooses, which the model never invokes for itself

The split is by who invokes them, and that is the distinction worth teaching. The model calls a tool,
the client reads a resource, and a person picks a prompt. There is no fourth primitive, whatever the
explainers say, and most published servers implement only the first of the three.

The fixture is the synthetic panel table in the kit, read at import, never written.

Run it by hand:  uv run mcp-server/tmb_server.py
Connect it:      claude mcp add tmb -- uv run --directory "$PWD" mcp-server/tmb_server.py
"""

from __future__ import annotations

import csv
from pathlib import Path

from fastmcp import FastMCP

# resolve() first, so the path holds when this file is reached through the symlink the Day 2 tutorial
# directory keeps, and matches how mcp-server/server.py finds the same fixture.
HERE = Path(__file__).resolve().parent
FIXTURE = HERE.parent / "data" / "assays.tsv"
PROVENANCE = "Synthetic fixture, SYN-panel-v2, 1.94 Mb coding footprint. Not patient data."

with FIXTURE.open() as handle:
    ROWS = tuple(csv.DictReader(handle, delimiter="\t"))

mcp = FastMCP("tmb-counter")


def _fraction(cut_off: float, tumour_type: str | None = None) -> dict:
    """The count itself, as a plain function.

    The tool and the resource both need this, and a decorated tool is not reliably callable as an
    ordinary function across fastmcp versions, so the arithmetic lives here and both primitives call
    it rather than one reaching inside the other.
    """
    rows = [r for r in ROWS if tumour_type is None or r["tumour_type"] == tumour_type]
    carriers = [r for r in rows if float(r["tmb_per_mb"]) >= cut_off]
    return {
        "cut_off": cut_off,
        "tumour_type": tumour_type or "all",
        "n": len(rows),
        "carriers": len(carriers),
        "fraction": round(len(carriers) / len(rows), 3) if rows else None,
        "provenance": PROVENANCE,
    }


@mcp.tool()
def tmb_high_fraction(cut_off: float, tumour_type: str | None = None) -> dict:
    """Count samples at or above a TMB cut-off, in mutations per megabase.

    Returns the numerator, the denominator and the fraction, and nothing per-sample.
    Optionally restricted to one tumour type.
    """
    return _fraction(cut_off, tumour_type)


@mcp.resource("tmb://cohort/summary", mime_type="text/markdown")
def cohort_summary() -> str:
    """What the cohort is, so a client can read the shape of the data without calling anything.

    A resource is fetched by the client rather than invoked by the model, which makes it the right
    home for the facts that never change: how many samples there are, which tumour types exist, and
    what the panel was. Those are what somebody needs before choosing a cut-off, and asking for them
    through a tool call would spend a turn of the model's attention on a constant.
    """
    types = sorted({row["tumour_type"] for row in ROWS})
    burdens = sorted(float(row["tmb_per_mb"]) for row in ROWS)
    middle = len(burdens) // 2
    median = burdens[middle] if len(burdens) % 2 else (burdens[middle - 1] + burdens[middle]) / 2
    lines = [
        "# TMB cohort summary",
        "",
        f"- samples: {len(ROWS)}",
        f"- tumour types: {', '.join(types)}",
        f"- TMB per Mb: {burdens[0]:.2f} to {burdens[-1]:.2f}, median {median:.2f}",
        f"- provenance: {PROVENANCE}",
        "",
        "Counts at the cut-offs the literature argues over:",
        "",
        "| cut-off | samples at or above | fraction |",
        "|---|---|---|",
    ]
    for cut_off in (10.0, 16.0, 20.0):
        result = _fraction(cut_off)
        lines.append(f"| {cut_off:g} | {result['carriers']} of {result['n']} | {result['fraction']} |")
    return "\n".join(lines)


@mcp.prompt()
def tmb_report(cut_off: float = 10.0, tumour_type: str | None = None) -> str:
    """Draft a short TMB report for one cut-off, citing the count rather than asserting it.

    A prompt is chosen by a person, so it carries the instructions somebody would otherwise retype
    every time, including the two that matter here: read the cohort resource before answering, and
    say the data is synthetic. Neither instruction is enforceable from a prompt, which is worth
    saying aloud, because what a prompt asks for a hook is what makes it happen.
    """
    scope = tumour_type or "the whole cohort"
    return (
        f"Write a short report on tumour mutational burden in {scope} at a cut-off of {cut_off} "
        "mutations per megabase.\n\n"
        "Work in this order. Read the resource tmb://cohort/summary first, so the sample count and "
        "the panel come from the server rather than from memory. Then call tmb_high_fraction with "
        f"cut_off={cut_off}"
        + (f" and tumour_type={tumour_type!r}" if tumour_type else "")
        + " and quote the numerator, the denominator and the fraction as it returns them.\n\n"
        "Two things to state plainly. The figures describe a synthetic fixture rather than patients, "
        "so no clinical claim follows from them. And a cut-off is a convention rather than a "
        "measurement, so name the one you used and do not defend it as though it were derived."
    )


if __name__ == "__main__":
    mcp.run()
