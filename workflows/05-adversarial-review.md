# Workflow 5 · Three hostile readings of your own analysis

**When you use it.** Before it goes to your PI, your programme team, or a journal.

**Agents.** `adversarial-statistician`, `clinical-translator`, `reproducibility-auditor`, and
`accessibility-reviewer` on the figures.

**Why fan out rather than ask once.** Each agent gets its own context and its own remit, so
they raise objections the others would not, so the output is the disagreement rather than the
verdict. A finding that survives three hostile readings is worth defending, and one that only
the friendly reading missed was never solid.

## The sequence

1. **Freeze what you are reviewing.** A commit, or a copy. Reviewing a moving target produces
   comments on code that no longer exists.
2. **Run all three in parallel** against the same frozen artefact. Do not tell them about each
   other, and do not tell them what you think is wrong.
3. **Read the reasoning, not the verdicts.** Each hands back a conclusion having burned its own
   context on the reading; a wrong summary is indistinguishable from a right one at the point it
   arrives, so the reasoning is the only check you have.
4. **Triage into three piles:** invalidates the conclusion, weakens it, cosmetic. Only the first
   pile blocks.
5. **Where two agents disagree,** that is the interesting part. Resolve it yourself rather than
   asking a fourth agent to arbitrate, because arbitration by a model that read neither original
   is just a coin toss with a rationale.
6. **Re-run the auditor** after fixes, since one fix routinely creates another problem.

## Where it goes wrong

Treating the agents as approvers. They find candidate problems and you decide which are real, so
an agent that reports nothing wrong has told you about itself rather than about the work.
