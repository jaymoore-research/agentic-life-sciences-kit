---
name: regulatory-boundary
description: Use whenever work might touch a regulated record — anything heading for a study report, a submission, a clinical dataset, a validated system, or any output supporting a safety, efficacy or quality claim. Also use when asked whether an agent may be used for a task.
---

# Knowing where to stop

## The line is what the output becomes, not what tool made it

21 CFR Part 11 attaches to electronic records that support regulatory decisions. It does not
attach to a tool. A literature search, a hypothesis, a draft analysis script that a human will
rerun and check is not a GxP record, and treating it as one is as wrong as treating a
submission input as exploratory.

The FDA drew this boundary itself. Its January 2025 draft guidance on AI supporting regulatory
decision-making states that while the drug product life cycle generally also includes drug
discovery, the use of AI for the purposes of drug discovery is not in the scope of that
guidance. Discovery-stage exploratory work sits outside it by the regulator's own words.

## Ask the question that decides it

Before starting, answer: **could this output, or anything derived from it, end up in a record
an inspector could ask to see?**

- **No** — exploratory research. Proceed. Scientific scepticism and your own verification are
  the controls, not validation paperwork.
- **Yes** — stop and say so. An unvalidated agent cannot produce content for a regulated
  record. That is not a matter of care or review; the system itself would have to be inside a
  validated boundary, categorised under GAMP, with the rigour scaled to how directly the output
  affects a quality or safety decision.
- **Unclear** — treat as yes and escalate, because asking costs a day and guessing wrong costs
  an inspection finding.

## Attribution always traces to a person

No framework treats a model as an attributable author. Under ALCOA+, attribution means a named
human. Whoever used the agent and submitted the work is accountable for it, including for a
citation it invented. Say this rather than leaving it implied.

## Reproducibility is a property of the process

A model does not give the same output for the same input the way deterministic software does.
Temperature sampling, batching and silent provider-side model updates all move it. Do not
promise reproducibility you cannot deliver; build it around the model instead:

- Pin the exact model version and record it as metadata alongside the output, the same
  discipline as pinning a library version
- Log the prompt and the parameters with the result
- Re-baseline when the version changes, because providers change models under a fixed name
- Put the reproducibility requirement on the downstream verification step, which is
  deterministic, rather than on the generation step, which is not

Temperature zero buys consistency, not correctness, and not bitwise identity across provider
infrastructure changes.

## Data never leaves without a sanctioned route

Compound structures, assay results, patient data and internal documents do not go into a public
API. They go through whatever enterprise gateway or tenancy the company has already approved,
or they do not go at all. "I stood up an integration on my laptop pointing at the shared drive"
is a security incident and not a workflow.

If the sanctioned route is unknown, that is a question for data governance before any real data
is used, not a judgement call for the person at the keyboard.

## What this file does not know

Nothing here is a statement of any particular company's internal policy. This is the public
regulatory landscape that internal policy sits inside. Where the two differ, internal policy
wins and you should say you do not know it rather than infer it.
