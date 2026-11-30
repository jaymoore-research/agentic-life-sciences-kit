# figure-loop · the agent cannot finish until a reviewer has looked at the figure

The write-up is [`examples/07-the-figure-loop.md`](../examples/07-the-figure-loop.md), and the
criteria restate [`skills/figure-standards`](../skills/figure-standards/SKILL.md). Everything here
exists to show one thing: a
`Stop` hook can refuse the agent's own exit until a fresh reviewer agent, looking at the rendered
PNG, says the figure is readable. The loop lives inside Claude Code rather than around it.

    ./reset.sh                                     # no plot.py, no figure, no attempts
    claude -p "$(cat GOAL.md)" --permission-mode bypassPermissions
    cat LOOP.md                                    # the record: the refusal, then the pass
    open figure.png

Four minutes thirty-six on the presenting machine, two attempts. The permission mode matters: the
agent has to run `uv run --with matplotlib python plot.py` to render, and a sandboxed Bash makes the
figure impossible to produce, which the gate then reports forever as "figure.png does not exist".
Run it interactively and approve the render instead if you would rather not use that flag in front
of a room.

## The pieces

`GOAL.md` is the whole prompt: three panels from `data/cohort.tsv`, one shared legend, 180 mm at
300 dpi. It asks for a distribution rather than a mean, a ranking with the medians labelled, and a
cumulative curve, which is enough complexity that the first render has something real wrong with it.

`.claude/hooks/figure-gate.py` is the loop. On `Stop` it runs the cheap assertions first — the figure
exists, it is newer than `plot.py`, it is a plausible size — because there is no point paying a
reviewer to look at a file that was never regenerated. Then it spawns `claude -p` with the image path
and the criteria, and that agent returns `{"readable": ..., "faults": [...]}`. A failing verdict
comes back as `{"decision": "block", "reason": ...}`, which refuses the stop and hands the faults to
the agent as its next instruction, in the same session with its context intact. Two guards: an
attempt budget of four, and `CLAUDE_FIGURE_REVIEW` in the reviewer's environment, without which the
reviewer would fire this hook on its own exit and review itself forever.

`.claude/review-criteria.md` is what the reviewer judges against, and it is Jay's settled figure
conventions rather than anything invented for the demo: no clipped text, no overlapping labels, the
legend once and inside the canvas, panel labels as `A.`, one font throughout, British spelling, units
on every axis, log10 where the range spans two decades. It says explicitly what is out of scope,
which is whether the science is interesting and anything about the code.

`data/cohort.tsv` is a synthetic 40-sample fixture, five tumour types, fixed seed. Not patient data,
and no sample corresponds to a person.

## The recorded run

Attempt one produced a competent figure and the reviewer refused it: panel B carried neither an axis
title nor category tick labels, so the five bars were identifiable only by colour through the shared
legend. Attempt two added both and passed. That fault is the argument for the whole design, because
no assertion over the PNG would ever have found it and every reader would have noticed it.

## Against a shell loop around the agent

Same back pressure, different mechanism. A `while` loop that restarts the agent every pass makes the
repository the memory, which is what you want when the work is longer than one context window. This
keeps the context and pays only for the fix. The division is identical in both: assert what has a
right answer, and pay an agent to look at what does not.
