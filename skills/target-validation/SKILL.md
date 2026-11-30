---
name: target-validation
description: Use when assessing whether a gene is a credible drug target — genetic evidence, tractability, expression specificity, safety liabilities — or when asked to compare or rank candidate targets.
---

# Assessing a target

## Genetic evidence first, expression second

Differential expression is the weakest common form of target evidence and the most frequently
cited. A gene being up in tumour versus normal says nothing about whether modulating it
changes the disease. Human genetic evidence of a causal direction is what actually predicts
clinical success: targets with genetic support succeed in the clinic at roughly twice the rate
of those without, which is the single most useful prior in the field.

So the order is:

1. Human genetics — GWAS with a credible causal gene assignment, rare coding variants,
   Mendelian disease, somatic driver status
2. Direction of effect — does loss or gain of function drive the phenotype, and does the
   proposed modality push the right way
3. Functional perturbation — CRISPR screens, and specifically dependency in the relevant
   lineage rather than pan-essentiality
4. Expression and specificity
5. Tractability

## Pan-essential is not a target

A gene that scores as a dependency in every cell line in DepMap is essential to cells, not
selectively required by the tumour. Check whether the dependency is lineage-restricted or
context-restricted, and name the contexts. Selective dependency is the finding, and universal
dependency is a toxicity warning.

## Say what the modality has to be

Tractability is modality-specific and the answer changes entirely between a small molecule, an
antibody, a degrader, an antibody-drug conjugate and an oligonucleotide. A transcription factor
with no binding pocket is intractable to a small molecule and perfectly reasonable for a
degrader. An intracellular target is unavailable to an antibody. State the modality assumption
before you assess tractability, and say if more than one is plausible.

## Safety comes from where else it is expressed

Check expression across normal tissues, and flag any target with meaningful expression in
heart, liver, marrow or CNS. For an oncology target the therapeutic index question is not
"does it kill the tumour" but "what else does it do at that exposure". Where a knockout mouse
or a human loss-of-function population exists, that is the best available read on chronic
inhibition and it should be cited.

## The output

A short structured assessment, not an essay:

- Target, and the modality assumed
- Genetic evidence, with the strongest single piece named and its source
- Direction of effect, and whether the modality matches it
- Dependency: lineage-selective or pan-essential, from which dataset
- Expression specificity, and the normal tissues that concern you
- Tractability for the stated modality
- Competitive position: what is already clinical against this target, and at what stage
- The three things that would most change this assessment if you learned them

## Stop conditions

Do not rank targets on a composite score without showing the components. A single number hides
the disagreement between the axes, and the disagreement is the information.

Where the evidence is only expression-based, say the target is unvalidated rather than weakly
validated. Those are different claims.
