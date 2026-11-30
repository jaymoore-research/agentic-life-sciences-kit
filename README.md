# Agentic life sciences kit

Everything from the Agentic AI for Life Sciences course that you can run on Monday, in the form the tools
actually read rather than as slides about it.

```
skills/       seven SKILL.md files — what an agent should know before it starts
agents/       five agent definitions — distinct remits, each with its own context
workflows/    six end-to-end workflows — the sequence, not the prose
examples/     six worked runs of those workflows, with the real inputs and the real output
figure-loop/  a runnable loop: a Stop hook that will not let an agent finish until a reviewer
              has opened the rendered figure and passed it
mcp-server/   a read-only MCP server skeleton with the controls a regulated company needs
mcp-remote/   the same server on a URL, so a room can point their own agents at one endpoint
data/         small synthetic inputs the two servers use
templates/    the starting files for a new skill or a new agent
```

## Install

Download the repository, then let the agent put it where its harness will find it.

```bash
git clone https://github.com/jaymoore-research/agentic-life-sciences-kit.git
cd agentic-life-sciences-kit
```

Per project rather than per user, use `.claude/skills/` and `.claude/agents/` in the repo you
are working in, which is the better default at a company because the conventions then travel
with the code rather than with the laptop.
Then open the folder in Claude Code and ask:

> Install the skills and agents in this repository so you can use them. Put them in this
> project's `.claude/` directory rather than my home directory, tell me which ones you
> installed, and then list them back to me from the files rather than from memory.

That is the install, and it is deliberately done by the agent rather than by a command you
paste. Working out where its own configuration lives is the smallest possible version of the
thing this kit is about, and if it gets it wrong you learn something about the harness before
you have trusted it with anything that matters.

If you would rather do it yourself, they are only files:

```bash
mkdir -p .claude/skills .claude/agents
cp -r skills/*  .claude/skills/
cp -r agents/*  .claude/agents/
```

Per project rather than per user is the better default at a company, because the conventions
travel with the code rather than with the laptop. Swap `.claude/` for `~/.claude/` if you want
them everywhere. Ask the agent to list what it loaded to confirm it worked.

## Skills

Eight specifications, loaded when relevant. Each says how to do something you would otherwise
re-explain in every prompt.

| Skill | Use it when |
|---|---|
| [`variant-interpretation`](skills/variant-interpretation/SKILL.md) | classifying or reporting a somatic or germline variant — HGVS, CIViC, OncoKB, COSMIC, ClinVar, "is this actionable" |
| [`target-validation`](skills/target-validation/SKILL.md) | assessing whether a gene is a credible drug target — genetic evidence, tractability, expression specificity, safety liabilities |
| [`biomarker-analysis`](skills/biomarker-analysis/SKILL.md) | writing or reviewing code that computes a biomarker from sequencing or assay data — TMB, allele frequency, any derived metric |
| [`literature-triage`](skills/literature-triage/SKILL.md) | searching, screening or summarising published work — PubMed sweeps, competitive landscape, "what is known about X" |
| [`reproducible-analysis`](skills/reproducible-analysis/SKILL.md) | writing analysis code somebody else will run or check — scripts, notebooks, pipelines, anything producing a number |
| [`figure-standards`](skills/figure-standards/SKILL.md) | producing any plot or figure, exploratory or for publication |
| [`regulatory-boundary`](skills/regulatory-boundary/SKILL.md) | work might touch a regulated record — a study report, a submission, a clinical dataset, a validated system |
| [`deck-build`](skills/deck-build/SKILL.md) | generating or editing a PowerPoint deck programmatically, and checking it actually renders |

A skill is a specification the agent loads when it is relevant. It says how to do a thing you
would otherwise re-explain in every prompt. It is not code and it is not a tool, so what it
changes is what the agent does with the tools it already has.

The reason to write them is measured rather than asserted. In Corpas et al. 2026, nine models
answered 44,550 pharmacogenomic questions. Free-prompted, the weakest model scored 62.8 per
cent and the strongest 90.7. Give the weakest model the skill and it reaches 91.0, which beats
every free-prompted model in the study, and the spread between models falls from 28.0 points
to 8.5.
## Agents

Five definitions, each with a distinct remit and its own context. They are adversarial on
purpose: an agent that agrees with you is not doing the job.

| Agent | What it does |
|---|---|
| [`adversarial-statistician`](agents/adversarial-statistician.md) | reviews an analysis, figure or claim for statistical soundness, from the position that it is probably wrong |
| [`reproducibility-auditor`](agents/reproducibility-auditor.md) | tries to rerun an analysis from what was left behind, and reports what stops it |
| [`clinical-translator`](agents/clinical-translator.md) | reads preclinical or computational work from the position of the clinic, and asks whether any of it would change what happens to a patient |
| [`data-governance-reviewer`](agents/data-governance-reviewer.md) | says what must not leave the building, what needs approval before it runs, and what is fine |
| [`accessibility-reviewer`](agents/accessibility-reviewer.md) | checks a figure, slide, document or interface can be read by everyone who has to read it |

Everything here is exploratory research tooling: literature, public data, analysis drafts, and
code you will rerun yourself. None of it is validated software and none of its output is a GxP
record.

## Workflows

Six sequences, written as the order to do things in rather than as prose about doing them.
Each names the skills it loads, where it goes wrong, and when to stop.

| | Workflow | The thing it teaches |
|---|---|---|
| 1 | [A variant to a decision](workflows/01-variant-to-decision.md) | curated sources need their review status or they mislead |
| 2 | [A target dossier from a gene symbol](workflows/02-target-dossier.md) | expression is the weakest evidence and the most cited |
| 3 | [A biomarker metric from an underspecified brief](workflows/03-biomarker-from-a-brief.md) | an agent's silence about a decision is not the absence of one |
| 4 | [A paper to a testable claim](workflows/04-paper-to-testable-claim.md) | insist on retrieval; a fluent summary of an unread paper is the danger |
| 5 | [Three hostile readings of your own analysis](workflows/05-adversarial-review.md) | the output is the disagreement, not the consensus |
| 6 | [Exposing an internal resource, properly](workflows/06-internal-data-through-mcp.md) | the controls are bolted on, and nothing stops you if you skip them |

Run them in that order the first time. One and three are the shortest and both fail in
instructive ways. Six is the one to read before anybody gets excited about pointing a server
at a real system.

## Worked examples

Six complete runs. Every API response, every agent review and every printed number came back from
the thing named above it on 6 August 2026, and example 7 on 14 August 2026. Nothing is
illustrative, and where a query failed the file shows the failure rather than tidying it away.

| | Example | Runs | What it shows that the workflow cannot |
|---|---|---|---|
| 1 | [A variant to a decision](examples/01-variant-to-decision.md) | [workflow 1](workflows/01-variant-to-decision.md) | ClinVar returning "Conflicting classifications of pathogenicity" as a string, over 54 submitters who do not agree |
| 2 | [A target dossier](examples/02-target-dossier.md) | [workflow 2](workflows/02-target-dossier.md) | two Open Targets associations 0.08 apart, one with a genetic score of 0.692 and the other 0.052 |
| 3 | [A biomarker from a brief](examples/03-biomarker-from-a-brief.md) | [workflow 3](workflows/03-biomarker-from-a-brief.md) | two implementations of the same metric on the same file, correlation −0.163 |
| 5 | [Adversarial review](examples/05-adversarial-review.md) | [workflow 5](workflows/05-adversarial-review.md) | three reviewers disagreeing with each other, not just with the analysis |
| 6 | [Internal data through MCP](examples/06-internal-data-through-mcp.md) | [workflow 6](workflows/06-internal-data-through-mcp.md) | what the audit log holds after a denied call |
| 7 | [The figure loop](examples/07-the-figure-loop.md) | [`figure-loop/`](figure-loop/) | a reviewer refusing a competent figure over a missing axis title, which no assertion over the file would have caught |

Workflow 4 has no worked example yet. Adding one is the most useful thing a first contributor
could do.

## The rest of the repository

```
templates/    the starting files for a new skill or a new agent
```
