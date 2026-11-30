---
name: biomarker-analysis
description: Use when writing or reviewing code that computes a biomarker from sequencing or assay data — tumour mutational burden, allele frequency, mutation counts, expression scores, any per-sample metric derived from a file.
---

# Computing a biomarker

## Define the denominator before you write a line of code

Most disagreements between two implementations of the same metric are disagreements about the
denominator, and they are silent. Tumour mutational burden is the standard example: mutations
per megabase of *what*. The panel's total footprint, its coding footprint, or the callable
footprint after coverage filtering are three different numbers, and they give three different
TMB values from identical variant calls.

Write the denominator into the code as a named constant with a comment saying where it came
from. If the specification does not state it, stop and ask. Do not pick one.

## Say which records qualify, in the code, in words

Before filtering, write down the inclusion rule as a sentence, then implement that sentence.
For a VCF the questions that must have answers are:

- Does `FILTER` have to be exactly `PASS`, or is `.` also acceptable
- Are multi-allelic sites split, and are they counted once or per allele
- Are indels included
- Is there a variant allele frequency floor, and is it applied before or after other filters
- Are synonymous variants counted
- Are germline variants removed, and by what — a matched normal, a population frequency cut,
  or a panel of normals

An implementation that answers these differently is not buggy. It is answering a different
question, which is worse, because the output still looks right.

## Never let the tool choose the filter silently

If you write code from an underspecified brief, put every decision you made at the top of the
file as an explicit block, and say in your reply which ones you invented. The failure mode is
not wrong code; it is code that quietly encodes a choice nobody made and that nobody can find
six months later.

## Check the result against something

A count that has never been checked against an independent path is a guess. Compute it a second
way — a different tool, a manual count on a subset, a known-answer sample — and report both. If
they disagree, that is the finding.

Report the count alongside the total: "131 of 200 records" rather than "131". A bare number
cannot be sanity-checked by the reader.

## Output conventions

- Print the filter criteria, then the counts, then the derived metric, in that order
- Give per-sample results as a table with the sample identifier first
- Round only at the point of display, never in the computation
- State the genome build and the annotation source with its version

## Stop conditions

Do not proceed when the sample-level metadata needed to interpret the metric is missing —
tumour purity, panel version, sequencing depth. Say what is missing and why it matters.

Do not compare a metric across panel versions or across assays without saying that you are
doing so and what the effect is likely to be. TMB is not comparable between a 0.8 Mb panel and
a 1.9 Mb panel without harmonisation.
