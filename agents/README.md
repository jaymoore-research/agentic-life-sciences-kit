# Agents

An agent is not a tool and not a skill. A skill equips one agent with how to do something,
whereas an agent is a distinct remit with its own context window, its own instructions and its
own view of the same work.

The point of running several is disagreement. Give the same analysis to the statistician, the
clinician and the reproducibility auditor and you get three different objections, none of which
the others would have raised, so what survives all three is what is worth keeping.

| Agent | Reads your work as | Best used on |
|---|---|---|
| `adversarial-statistician` | someone looking for the defect | analyses, figures, any quoted result |
| `clinical-translator` | someone who has watched translation fail | target proposals, biomarker claims |
| `reproducibility-auditor` | someone who has to rerun it next year | repositories, notebooks, scripts |
| `data-governance-reviewer` | someone who says no before it costs you | anything pointing at real data |
| `accessibility-reviewer` | everyone who has to read it | slides, figures, documents |

Each burns its own context on the reading and hands back a conclusion, so the parent pays for
the answer rather than for the search. That is also the limitation, because the parent cannot
see the working, and a wrong summary is indistinguishable from a right one at the point it
arrives. Read the reasoning rather than only the verdict.
