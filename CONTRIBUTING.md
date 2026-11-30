# Contributing a skill or an agent

This kit grows by scientists adding what they know rather than by a maintainer writing more of
it alone. If you came here from the Agentic AI for Life Sciences course, this is the whole path from "I
have a workflow worth writing down" to a merged pull request.

You do not need to be a software engineer to contribute. You need a workflow you actually run,
and the discipline to write down what you know rather than what sounds thorough.

## The one rule that matters most

A skill says how to do a thing. It is not documentation and it is not code.

Documentation describes what exists and code executes, while a skill sits between the two and
changes what an agent does with the tools it already has, the next time the situation it names
comes up. If you find yourself writing "this tool computes TMB by dividing variants by panel
size", you are writing documentation and it belongs in a README. If you find yourself writing a
script, that is code and it belongs in the repository the skill is about.

The test is whether someone could follow your skill by hand, without an agent, using it as an
instruction sheet. If they could, you have written a skill. If the file only makes sense as a
description of something else, rewrite it or take it elsewhere.

## What a good skill looks like

Read `skills/biomarker-analysis/SKILL.md` first. It is short, it states a rule, it says why the
rule exists, and it says what to do when the rule is not met. That shape of rule, reason and
stop condition is what to aim for.

A good skill:

- Comes from a real mistake or a real disagreement rather than from a hypothetical. The best
  skills in this kit exist because two people got different numbers from the same brief, or
  because a review caught something a first draft missed. If you cannot point to the moment the
  skill would have helped, it is probably not ready.
- Names one recurring situation rather than a whole domain. "How to compute a biomarker" is a
  skill, and "oncology data science" is not, because it is too big to load usefully and too
  vague to test.
- States the rule as an instruction rather than as background. "Define the denominator before
  you write a line of code" is a skill, whereas "denominators matter in TMB calculation" is a
  fact, and an agent does not know what to do with a fact.
- Says where to stop. The best skills in this kit have a stop conditions section giving the
  point at which the honest answer is "I do not have enough to do this" rather than a guess
  dressed up as an answer. If your skill has no failure mode, you have probably not thought
  about what goes wrong yet.
- Is short. Every skill loaded costs context on every turn for the rest of the session, so if
  your skill runs past a page it is probably two skills, or it is explaining rather than
  instructing.

## The frontmatter it needs

Every skill is a file at `skills/<skill-name>/SKILL.md`, and it opens with YAML frontmatter:

```yaml
---
name: your-skill-name
description: Use when [the specific situation] — [what it involves, in the words someone would actually use].
---
```

Two rules the validator enforces, both worth understanding rather than just satisfying:

- `name` matches the directory it lives in, exactly, in lower case with hyphens. The harness
  that loads skills matches on this, so a mismatch is not cosmetic and the skill silently fails
  to load correctly.
- `description` says when to use the skill rather than what it is. "Handles biomarker
  calculations" is what it is, and "use when writing or reviewing code that computes a biomarker
  from sequencing or assay data" is when to use it, which is the difference between an agent
  finding your skill at the right moment and never finding it at all. Write the description as
  the sentence you would say out loud to a colleague who asked when they would reach for it.

## Where the file goes

```
skills/<your-skill-name>/SKILL.md
```

The directory name and the `name:` field must match. If your skill needs a supporting file such
as a lookup table or a template, put it alongside `SKILL.md` in the same directory and reference
it by relative path.

An agent is a different thing, a whole file at `agents/<your-agent-name>.md` with its own
frontmatter of `name`, `description` and `tools`. Write an agent when you want a distinct,
adversarial or specialist reading of a piece of work, and see `agents/README.md` for what that
means and when a skill is the wrong shape for what you want. Most contributions should be
skills, so write an agent only when the point is disagreement between separate readings rather
than extra instructions for the same one.

Use `templates/skill-template/SKILL.md` and `templates/agent-template.md` as your starting
files. Copy one rather than starting from a blank page.

## How to test it before you submit it

A skill that has never been run is a guess about what an agent needs. Before opening a pull
request:

1. Copy it into a working project.

   ```bash
   mkdir -p .claude/skills/your-skill-name
   cp skills/your-skill-name/SKILL.md .claude/skills/your-skill-name/
   ```

2. Run the situation it names, on a real or synthetic piece of work, with the skill present and
   without it. If the two runs come out the same, either the skill is not adding anything or you
   have not found the situation that triggers it.
3. Check it against the frontmatter rules by hand. Does `name` match the directory, does
   `description` read as "use when", and is there anything left in the file that reads like a
   placeholder such as `TODO`, `TBD`, `[your text here]` or a stray example you meant to replace?
4. Run the validator the same way the pull request will.

   ```bash
   uv run scripts/validate_kit.py
   ```

   Fix everything it reports. It checks exactly the things above, mechanically, so there is no
   reason for a pull request to fail on them.

## Before you submit anything that touched real data

Nothing in this kit points at anything real, on purpose, for the reasons in `data/README.md`
and `skills/regulatory-boundary/SKILL.md`. If the workflow your skill came from involved a real
compound, target, assay or patient record, do not put any of that into the skill, the example
or the pull request description. Describe the situation in the abstract, and if you need a
worked example, build one from synthetic data the way `data/assays.tsv` was built.

If you are contributing on your employer's time, using what you learned at work, check with
your own organisation before the pull request goes up rather than after. That is not this
project's rule to enforce, and `LICENCE-NOTES.md` sets out why it is a real gate rather than a
formality.

## Opening the pull request

Sign off your commit with `git commit -s`, which adds a line certifying that you wrote this or
otherwise have the right to submit it under the project's licence. `LICENCE-NOTES.md` explains
why this project uses that mechanism rather than a heavier one, and why it exists at all, which
is that this repository's licence cannot give you permission your employer has not given you.

Use the pull request template. It asks three questions and all three have to have real answers:
what workflow the skill came from, what mistake it stops the agent making, and whether you
tested it on real work. "N/A" on any of the three is a sign the contribution is not ready
rather than a box to tick past.

## What happens after

A maintainer reads the skill and the answers to the three questions rather than only the diff.
The bar is the one this file has been describing throughout, which is whether the skill names
one real situation, states the rule as an instruction, and says where it stops. Skills that pass
get merged, and skills that are documentation, code, or too broad to load usefully get a comment
saying which, and a chance to narrow.
