---
name: reproducible-analysis
description: Use when writing analysis code that someone else will run or check — scripts, notebooks, pipelines, anything producing a number or a figure that will be quoted.
---

# Writing an analysis someone can rerun

## Record what produced the number, with the number

Every output carries its provenance in the file, not in someone's memory: input file paths with
checksums, the genome build, the annotation version, the tool versions, the parameters, and the
date it ran. Without those, a figure is decoration rather than a result.

## One script, one question, run top to bottom

If it cannot run from a clean interpreter in one pass, it is not reproducible, whatever it does
interactively. No hidden state, no cells run out of order, no manual step in the middle.

Pin dependencies with exact versions. For Python here that means a `uv` inline script header or
a lockfile, not a bare import list.

## Seed everything that samples

Any resampling, permutation, cross-validation split or stochastic model gets an explicit seed,
set at the top and printed in the output. An unseeded bootstrap is a different analysis each
time it runs, and nobody will notice until two people quote different confidence intervals.

## Fail loudly on the assumptions

Assert what must be true rather than assuming it: expected row counts, no duplicate sample
identifiers, no unexpected nulls in a key column, categories matching the expected set. A silent
join that dropped a third of the samples is the most common way an analysis goes wrong, and an
assertion on row count catches it in the second it happens rather than in review.

## Separate the data, the analysis and the presentation

Read, compute, then plot, in three sections or three files. Mixing them makes it impossible to
change the figure without rerunning the computation, and impossible to check the computation
without reading past the styling.

## Numbers in the text come from the code

Never type a result into prose by hand. Compute it, store it, and interpolate it, so the text
cannot drift from the analysis when the input changes. Where that is impractical, say in the
text where the number came from.

## Stop conditions

Do not produce a final figure from data you have not summarised first. Look at the
distributions, the missingness and the group sizes before anything is plotted.

Where an analysis choice is arbitrary, run it both ways and report both. A result that survives
only one reasonable choice of threshold is a result about the threshold.
