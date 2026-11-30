---
name: variant-interpretation
description: Use when classifying, annotating or reporting a somatic or germline variant in an oncology context — anything involving HGVS notation, CIViC, OncoKB, COSMIC, ClinVar, gnomAD, or a question of the form "is this variant actionable".
---

# Interpreting a variant

## Say which framework you are using, before you classify anything

Two different systems are in play and they are routinely confused:

- **AMP/ASCO/CAP 2017** tiers somatic variants by *clinical actionability*: Tier I strong
  clinical significance, Tier II potential, Tier III unknown, Tier IV benign or likely benign.
- **ACMG/AMP 2015** classifies germline variants by *pathogenicity* on a five-point scale from
  benign to pathogenic, built from weighted evidence codes (PVS1, PS1–4, PM1–6, PP1–5 and the
  benign counterparts).

A somatic variant does not get an ACMG class and a germline variant does not get a tier. If
the sample type is not stated, ask rather than assume.

## Always resolve the variant to a specific transcript

`c.` notation is meaningless without a transcript. `BRAF c.1799T>A` is only V600E on
`NM_004333.6`. Write the full `NM_…:c.…` and the protein consequence together, and prefer a
MANE Select transcript where one exists. If the input gives a bare protein change, say which
transcript you assumed and that you assumed it.

## Population frequency is evidence of benignity, not of pathogenicity

Query gnomAD for the allele frequency, and read it against the disease. A variant at 2 per
cent in any population is not causing a rare cancer predisposition syndrome. Report the
popmax filtering allele frequency rather than the global frequency, because the global figure
hides a variant that is common in one ancestry group.

Absence from gnomAD is weak evidence. Plenty of positions are poorly covered, so check the
coverage at the site before treating absence as meaningful.

## Never report a ClinVar classification without its review status

A "pathogenic" assertion from one submitter with no assertion criteria is not the same claim
as a two-star reviewed consensus, and treating them alike is the single most common error in
automated variant reports. Give the star rating, the number of submitters, and whether they
conflict. If submitters conflict, say so rather than reporting the majority.

## The output

For each variant, in this order:

1. Gene, transcript, `c.` and `p.` notation, genomic coordinate with assembly (GRCh38 unless
   told otherwise, and say which)
2. Consequence and affected domain
3. gnomAD popmax filtering AF, with the ancestry group, and coverage at the site
4. ClinVar: classification, review status in stars, submitter count, conflicts. ClinVar is a
   germline resource, so for a somatic call cite it as context and never as the basis of a tier
5. Somatic evidence, which is the primary evidence for a somatic call: CIViC evidence items with
   their level and direction, OncoKB level, COSMIC recurrence, hotspot status
6. The classification with the framework named, and the specific evidence codes or tier
   criteria that got you there
7. What you could not determine, listed explicitly

## Stop conditions

Say "insufficient evidence" and stop rather than reaching, because an unclassified variant
reported honestly is useful and a confidently wrong tier is not.

Do not compute a classification from the literature alone when a curated source disagrees.
Report the disagreement and let a human resolve it.

Never state that a variant is actionable for a specific therapy without naming the evidence
level and the tumour type the evidence came from. Actionability is tumour-context dependent:
BRAF V600E is Tier I in melanoma and does not carry the same weight in colorectal cancer,
where single-agent BRAF inhibition performs poorly because of EGFR feedback reactivation.
