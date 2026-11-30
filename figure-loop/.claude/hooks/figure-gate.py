#!/usr/bin/env python3
"""The loop: a Stop hook that will not let the agent finish until a reviewer has looked at the figure.

Claude Code fires `Stop` when the agent believes it has finished. This hook does two things at that
moment. First the mechanical checks, which are cheap and have right answers: the figure exists, it is
newer than the script that claims to have made it, and it is a plausible size. Then the part no
assertion can do, which is whether the figure is readable: a fresh agent with no memory of this
session opens the PNG, judges it against the conventions in `review-criteria.md`, and returns a
verdict as JSON.

A failing verdict comes back as `{"decision": "block", ...}`, which refuses the stop and hands the
reviewer's faults to the agent as its next instruction. So the loop is Claude Code's own: same
session, same context, no restart, and it ends when a reviewer says the figure is readable rather
than when the agent says it is finished.

Two guards. An attempt budget, so a fault the agent cannot fix costs a bounded number of rounds
rather than the afternoon. And CLAUDE_FIGURE_REVIEW in the environment, which the reviewer runs with,
because a reviewer that fired this hook on its own exit would review itself forever.
"""
import datetime
import json
import os
import pathlib
import subprocess
import sys

BUDGET = 4
HERE = pathlib.Path(__file__).resolve().parents[2]
FIGURE = HERE / "figure.png"
SCRIPT = HERE / "plot.py"
CRITERIA = HERE / ".claude" / "review-criteria.md"
ATTEMPTS = HERE / ".loop-attempts"
RECORD = HERE / "LOOP.md"


def note(line):
    stamp = datetime.datetime.now().strftime("%H:%M:%S")
    with RECORD.open("a") as fh:
        fh.write(f"- {stamp} {line}\n")


def mechanical():
    """The cheap assertions. Returns a list of faults, empty when they all pass."""
    if not FIGURE.exists():
        return ["figure.png does not exist"]
    faults = []
    if not SCRIPT.exists():
        faults.append("plot.py does not exist, so the figure is not reproducible")
    elif FIGURE.stat().st_mtime < SCRIPT.stat().st_mtime:
        faults.append("figure.png is older than plot.py, so the script has not been re-run")
    if FIGURE.stat().st_size < 20_000:
        faults.append(f"figure.png is only {FIGURE.stat().st_size} bytes, which is not a full figure")
    return faults


def review():
    """The judgement. A fresh agent opens the PNG and answers against the criteria."""
    prompt = (
        f"Read the image at {FIGURE} and judge it against every convention in "
        f"{CRITERIA}, which you should read first.\n\n"
        "You are reviewing a rendered figure, not code. Look at the image itself and be specific "
        "about what you can see: name the panel and the text when you report a fault. Judge only "
        "readability and the stated conventions, not whether the science is interesting.\n\n"
        "Reply with JSON and nothing else: "
        '{"readable": true|false, "faults": ["one specific, fixable fault per entry"]}. '
        "Set readable to false if any convention is broken. An empty faults list means it passes."
    )
    env = dict(os.environ, CLAUDE_FIGURE_REVIEW="1")
    run = subprocess.run(
        ["claude", "-p", prompt],
        cwd=HERE, capture_output=True, text=True, env=env, timeout=300,
    )
    text = run.stdout.strip()
    start, end = text.find("{"), text.rfind("}")
    if start == -1 or end == -1:
        return False, [f"the reviewer did not return JSON: {text[:200] or run.stderr[:200]}"]
    try:
        verdict = json.loads(text[start:end + 1])
    except json.JSONDecodeError as exc:
        return False, [f"the reviewer returned unparseable JSON: {exc}"]
    return bool(verdict.get("readable")), [str(f) for f in verdict.get("faults", [])]


def main():
    json.load(sys.stdin)

    if os.environ.get("CLAUDE_FIGURE_REVIEW"):
        return 0  # the reviewer's own exit, which this hook must not judge

    attempt = int(ATTEMPTS.read_text().strip()) + 1 if ATTEMPTS.exists() else 1
    ATTEMPTS.write_text(f"{attempt}\n")

    faults = mechanical()
    stage = "mechanical"
    if not faults:
        readable, faults = review()
        stage = "reviewer"
        if readable and not faults:
            note(f"attempt {attempt}: reviewer passed the figure — stop allowed")
            print("FIGURE ACCEPTED: mechanical checks pass and the reviewer found it readable")
            return 0

    listed = "\n".join(f"- {f}" for f in faults)
    if attempt >= BUDGET:
        note(f"attempt {attempt}: {stage} still failing, budget of {BUDGET} spent — stop allowed")
        print(f"attempt budget of {BUDGET} spent with the figure unaccepted:\n{listed}", file=sys.stderr)
        return 0

    note(f"attempt {attempt}: blocked by the {stage} check — {faults[0]}")
    print(json.dumps({
        "decision": "block",
        "reason": (
            f"{'A reviewer looked at figure.png' if stage == 'reviewer' else 'The figure did not reach the reviewer'}"
            f" and it is not ready (attempt {attempt} of {BUDGET}). Faults:\n{listed}\n\n"
            "Fix plot.py, re-run it so figure.png is regenerated, then finish. Do not edit the "
            "review criteria or anything under data/."
        ),
    }))
    return 0


if __name__ == "__main__":
    sys.exit(main())
