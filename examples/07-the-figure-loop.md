# Example 7 · A reviewer that opens the figure and refuses it

Runs [`figure-loop/`](../figure-loop/), which is a runnable directory rather than a workflow file.
Criteria: [`skills/figure-standards`](../skills/figure-standards/SKILL.md), restated as things a
reviewer can see in a rendered image.

Every line quoted below came back from the run on **14 August 2026** on one laptop. The figure the
run produced, the script that made it and the loop record are in
[`figure-loop/_recorded/`](../figure-loop/_recorded/) exactly as they were written.

## What it shows you that a check cannot

The other examples in this kit assert things with right answers: a count against a file, a
correlation between two implementations, a classification string returned by ClinVar. A figure is
where that runs out. Whether a tick label overlaps the panel next to it is invisible to every
assertion you can write over a PNG, and obvious the moment something looks at the picture. So the
criterion here is an agent, and the loop ends when that agent says the figure is readable rather
than when the agent making it says it is finished.

## The mechanism

Claude Code fires `Stop` when the agent believes it has finished. A hook on that event can return
`{"decision": "block", "reason": ...}`, which refuses the exit and hands the reason back as the next
instruction, in the same session with the context intact. Four lines of `settings.json`:

```json
{
  "hooks": {
    "Stop": [
      {
        "matcher": "*",
        "hooks": [
          {
            "type": "command",
            "command": "python3 \"$CLAUDE_PROJECT_DIR/.claude/hooks/figure-gate.py\""
          }
        ]
      }
    ]
  }
}
```

`figure-gate.py` runs the cheap assertions first, because there is no point paying a reviewer to
look at a file that was never regenerated: the figure exists, it is newer than `plot.py`, it is a
plausible size. Only then does it spawn a fresh `claude -p` with the image path and the criteria,
and that agent returns `{"readable": ..., "faults": [...]}`.

Two guards. An attempt budget of four, so a fault the agent cannot fix costs a bounded number of
rounds rather than the afternoon. And `CLAUDE_FIGURE_REVIEW` in the reviewer's environment, checked
at the top of the hook, without which the reviewer fires the same hook on its own exit and reviews
itself forever.

## The prompt, which never mentions the fault

`GOAL.md` in full, and it is everything the agent is told:

> Write `plot.py`, run it, and produce `figure.png`: one figure, three panels, from
> `data/cohort.tsv` (columns `sample_id`, `tumour_type`, `tmb_per_mb`).
>
> - A. tumour mutational burden by tumour type, showing the distribution, not just a mean
> - B. the same five types ranked by median burden, with the median value labelled on each
> - C. the cumulative distribution of burden across the whole cohort
>
> One shared legend for the whole figure. Sized for a slide at 180 mm wide, 300 dpi. The
> conventions in `.claude/review-criteria.md` apply, and a reviewer will open the rendered image
> and judge it against them before you are allowed to finish.
>
> Use `uv run --with matplotlib python plot.py`. Do not edit anything under `data/`.

## What the reviewer is asked

Built by the hook and handed to an agent with no memory of the session:

> Read the image at `figure.png` and judge it against every convention in `review-criteria.md`,
> which you should read first.
>
> You are reviewing a rendered figure, not code. Look at the image itself and be specific about
> what you can see: name the panel and the text when you report a fault. Judge only readability and
> the stated conventions, not whether the science is interesting.
>
> Reply with JSON and nothing else: `{"readable": true|false, "faults": ["one specific, fixable
> fault per entry"]}`. Set readable to false if any convention is broken. An empty faults list means
> it passes.

The out-of-scope clause is doing real work. A reviewer with no instruction about scope returns
opinions about colour and about whether the analysis was worth doing, and neither is actionable.

## The run

Four minutes thirty-six, two attempts. `LOOP.md`, written by the hook, verbatim:

```
- 12:19:03 attempt 1: blocked by the reviewer check — Panel B's y axis carries neither an axis
  title nor category tick labels, so the five bars are identifiable only by colour through the
  shared legend; give it a title (e.g. 'Tumour type') and category labels as in panel A.
- 12:20:31 attempt 2: reviewer passed the figure — stop allowed
```

Attempt one was not a bad figure. It was three correct panels, the right data, sensible colours,
and one thing wrong that no assertion over the file would ever have found and every reader would
have noticed within a second. Attempt two added the axis title and the category labels and passed.
The accepted figure is [`_recorded/figure.png`](../figure-loop/_recorded/figure.png) and the script
that made it is beside it.

## What this costs, and when not to do it

Every attempt spends a full agent turn on the review, so this is worth it for an artefact somebody
will read and not worth it for a plot you are about to throw away. The honest accounting is that the
loop replaces the third pass of a human looking at the figure and saying "panel B has no axis
title", which in one of us took 644 figure prompts across 22 projects to keep doing by hand.

The division is the same one the rest of this kit runs on: assert what has a right answer, and pay
an agent to look at what does not. A reviewer catches a missing axis title and an unreadable label.
It does not catch a correctly rendered figure of the wrong cohort, because nothing in the image is
internally inconsistent. That one is still yours.

## Running it

```sh
cd figure-loop
./reset.sh
claude -p "$(cat GOAL.md)" --permission-mode bypassPermissions
cat LOOP.md
open figure.png
```

`./reset.sh` before every run, because a finished figure passes on the first `Stop` and you see no
loop at all. The permission mode matters: the agent has to run `uv run --with matplotlib python
plot.py` to render, and a sandboxed Bash makes the figure impossible to produce, which the gate then
reports forever as `figure.png does not exist`. Run it interactively and approve the render instead
if you would rather not use that flag.
