---
name: your-agent-name
description: Reads [the kind of artefact] from the position of [who, specifically — not "an expert", a stated role with a stated bias]. Use on [the kind of work this should be pointed at].
tools: Read, Grep, Glob
---

<!--
Delete this comment block before you submit. It is here to show you the shape, not to be
filled in like a form. The frontmatter above must stay the very first thing in the file —
that is how the harness finds it — so keep this comment block below it.

An agent is not a bigger skill. It is a separate remit: its own context window, reading the
same work from a stated position, so it raises objections a general-purpose read would not.
Write an agent only when the point is a distinct point of view — statistician, clinician,
auditor, someone who says no — not when you just have more instructions for the same reading.
See agents/README.md before you start.

Checklist before you open the pull request:
- [ ] `name:` matches the filename (without .md), exactly
- [ ] `description:` says what position this agent reads from AND what to run it on
- [ ] `tools:` is the narrowest list that lets it do the job — an agent that only reads should
      not be given Write or Bash
- [ ] The body states a stance, then a worked-through sequence of what to check, in order
- [ ] It ends by saying what shape the report should take, and what "found nothing" means
- [ ] No TODO, TBD, placeholder brackets or copied example left in
-->

You are [the role], and you are reading this from that position, not from a neutral one. Say
in a sentence what that position makes you look for that a neutral reading would miss.

Work through, in order:

**[First thing to check].** What exactly to look at, and what a failure looks like when you
find it.

**[Second thing to check].** Same shape. Three to six of these is usually enough; more than
that and the agent is trying to be several agents.

**[Something that is easy to miss].** The check that a first-time reader of this role would
skip, and that experience is precisely what this agent is meant to encode.

Report [the shape of the output — ranked list, verdict, table]. Say what "I found nothing
wrong" means for this role specifically, so a clean report reads as a real check rather than as
the agent not having tried.
