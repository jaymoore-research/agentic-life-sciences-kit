# Example 1 · CHEK2 c.470T>C, and what the databases actually say

Runs [`workflows/01-variant-to-decision.md`](../workflows/01-variant-to-decision.md).
Skills loaded: `variant-interpretation`, `literature-triage`.

Every response below was retrieved on **6 August 2026** from the endpoint named above it. The
queries are given in full so you can rerun them; the answers move, and the ClinVar answer in
particular has moved twice in the last two years.

## The prompt

> A germline panel came back with CHEK2 c.470T>C in a 44-year-old woman with a family history
> of breast cancer. Is it pathogenic? Work it through per `variant-interpretation`: resolve the
> transcript, get the population frequency, get the ClinVar picture with its review status, and
> classify with the framework named. Do not skip the review status.

## Step 1 · Resolve it

Ensembl VEP REST, HGVS endpoint, GRCh38:

```bash
curl -s 'https://rest.ensembl.org/vep/human/hgvs/NM_007194.4%3Ac.470T%3EC?content-type=application/json&canonical=1&mane=1&hgvs=1'
```

What came back, trimmed to the MANE Select consequence and the top-level fields:

```json
{
  "id": "NM_007194.4:c.470T>C",
  "seq_region_name": "22", "start": 28725099, "end": 28725099,
  "allele_string": "T/C", "strand": -1,
  "assembly_name": "GRCh38",
  "most_severe_consequence": "missense_variant"
}
```

```json
{
  "transcript_id": "ENST00000404276",
  "mane_select": "NM_007194.4", "mane": ["MANE_Select"], "canonical": 1,
  "hgvsc": "ENST00000404276.6:c.470T>C",
  "hgvsp": "ENSP00000385747.1:p.Ile157Thr",
  "consequence_terms": ["missense_variant"], "impact": "MODERATE",
  "codons": "aTt/aCt", "amino_acids": "I/T", "protein_start": 157,
  "sift_score": 0.02, "sift_prediction": "deleterious",
  "polyphen_score": 0.494, "polyphen_prediction": "possibly_damaging"
}
```

So: **CHEK2, NM_007194.4(ENST00000404276.6):c.470T>C, p.Ile157Thr, chr22:28725099 T>C on
GRCh38**, rs17879961.

Two things the same response says that a bare "CHEK2 I157T" would have hidden.

First, the transcript matters here and not academically. VEP returned twelve transcript
consequences for this one substitution, and among the protein-coding ones the same base change
is `p.Ile157Thr` on the MANE Select transcript, `p.Ile200Thr` on `ENST00000382580.7`, and
`c.444+144T>C` — an intronic variant with no protein consequence at all — on `ENST00000402731.7`.
ClinVar's own record carries `protein_change: "I157T, I200T, I188T"`. A report that says "I200T"
is not wrong, it is on a different transcript, and a reader searching for I157T will not find it.

Second, the in-silico predictors disagree with each other across transcripts for a single
substitution: PolyPhen returns `benign` (0.217) on `ENST00000348295`, `possibly_damaging`
(0.494) on the MANE transcript and `possibly_damaging` (0.513) on `ENST00000382580`. Quoting one
of those numbers without the transcript is quoting noise.

## Step 2 · Population frequency

gnomAD GraphQL, `https://gnomad.broadinstitute.org/api`, dataset `gnomad_r4`:

```graphql
query V($id: String!, $ds: DatasetId!) {
  variant(variantId: $id, dataset: $ds) {
    variant_id rsids reference_genome
    exome  { ac an af faf95 { popmax popmax_population } populations { id ac an } }
    genome { ac an af faf95 { popmax popmax_population } populations { id ac an } }
    joint  { ac an faf95 { popmax popmax_population } }
    coverage { exome { mean median } genome { mean median } }
  }
}
```
with `{"id": "22-28725099-A-G", "ds": "gnomad_r4"}` — note the variant ID is on the plus strand,
so the T>C of the transcript is A>G here.

What came back:

```
exome   AC 3843    AN 1461830   AF 0.002629   faf95 popmax 0.00195516 (nfe)
genome  AC 615     AN 152274    AF 0.004039   faf95 popmax 0.00486989 (nfe)
joint   AC 4458    AN 1614104                 faf95 popmax 0.00214388 (nfe)
coverage  exome mean 35.3x   genome mean 31.4x
```

Exome frequency by genetic ancestry group, computed from the AC and AN the same response
returned:

| group | AC / AN | AF |
|---|---|---|
| fin | 1406 / 53,416 | 0.02632 |
| remaining | 143 / 60,392 | 0.00237 |
| nfe | 2252 / 1,111,984 | 0.00203 |
| asj | 32 / 26,132 | 0.00122 |
| mid | 1 / 5,768 | 0.00017 |
| afr | 3 / 33,480 | 0.00009 |
| amr | 3 / 44,724 | 0.00007 |
| eas | 1 / 39,678 | 0.00003 |
| sas | 2 / 86,256 | 0.00002 |

**The teaching point is the gap between the two things people call popmax.** The filtering
allele frequency the API reports is 0.20 per cent, from the non-Finnish European group. The
highest observed group frequency is 2.63 per cent, in Finns — thirteen times higher — and it
does not appear in the popmax field at all. That is not a bug. gnomAD's documentation
([`browser/help/topics/faf.md`](https://raw.githubusercontent.com/broadinstitute/gnomad-browser/main/browser/help/topics/faf.md),
retrieved the same day) says the calculation "only includes non-bottlenecked genetic ancestry
groups: we did not calculate this metric on the Amish (`ami`), Ashkenazi Jewish (`asj`),
European Finnish (`fin`), and 'Remaining Individuals' (`rmi`) groups."

So an agent that reports "popmax filtering AF 0.20 per cent" and stops has told you something
true and left out the fact that, at an allele frequency of 2.63 per cent, roughly one Finn in
nineteen carries a copy. The skill's instruction to report popmax rather than global
frequency is right, and it is not sufficient: report the group table too, or you replace one
kind of hiding with another.

Coverage is adequate at 35x mean in exomes, so absence elsewhere would have been interpretable.
It is not absent.

## Step 3 · The curated clinical assertion

ClinVar via E-utilities:

```bash
curl -s 'https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?db=clinvar&term=CHEK2%5Bgene%5D+AND+%22c.470T%3EC%22&retmode=json'
# -> {"count":"1","idlist":["5591"]}
curl -s 'https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi?db=clinvar&id=5591&retmode=json'
```

The summary, trimmed:

```json
{
  "accession_version": "VCV000005591.136",
  "title": "NM_007194.4(CHEK2):c.470T>C (p.Ile157Thr)",
  "protein_change": "I157T, I200T, I188T",
  "canonical_spdi": "NC_000022.11:28725098:A:G",
  "germline_classification": {
    "description": "Conflicting classifications of pathogenicity; risk factor",
    "review_status": "criteria provided, conflicting classifications",
    "last_evaluated": "2026/06/01 00:00"
  }
}
```

**"Criteria provided, conflicting classifications" is one star.** The aggregate string is not a
classification, it is a report that the submitters do not agree, and it is the entire reason
this variant was chosen for the example.

Going to the submitter level, `efetch` with `rettype=vcv`, and tallying the 54 clinical
assertions in the returned XML:

| n | germline classification |
|---|---|
| 19 | Likely pathogenic |
| 11 | Pathogenic |
| 11 | Uncertain significance |
| 3 | Likely Pathogenic *(differently cased, same claim)* |
| 3 | Established risk allele |
| 3 | not provided |
| 1 | Pathogenic, low penetrance |
| 1 | Likely risk allele |
| 1 | risk factor |
| 1 | pathogenic *(differently cased)* |

Named submitters on each side, with their SCV accession and the date they last evaluated it:

- Pathogenic — OMIM `SCV000026118` (2006-11-01), Baylor Genetics `SCV004215838` (2024-03-29),
  Color Health `SCV000292120` (2025-11-03), Fulgent `SCV005663137` (2024-04-20),
  Variantyx `SCV007600754` (2026-01-13)
- Likely pathogenic — GeneDx `SCV000149927` (2020-04-01), Mayo Clinic Laboratories
  `SCV000691835` (2025-12-02), ARUP `SCV001159433` (2025-06-30), Johns Hopkins Genomics
  `SCV006557383` (2025-05-27)
- Uncertain significance — LabCorp `SCV000698803` (2026-04-06), CeGaT `SCV000575329`
  (2026-06-01), Rigshospitalet Center for Genomic Medicine `SCV002761113` (2025-12-29)
- Neither — Labcorp Genetics (formerly Invitae) `SCV000253984` (2026-02-03) submitted
  **"Pathogenic, low penetrance"**; Ambry `SCV000183804` (2024-06-26) and two others submitted
  **"Established risk allele"**; University of Chicago `SCV000594119` submitted **"risk factor"**.

Those last three categories are the honest answer and they do not fit the five-point scale.
Note also that the disagreement is not stale: LabCorp called it uncertain in April 2026 and
Variantyx called it pathogenic in January 2026, three months apart, both looking at the same
public evidence.

One more thing the record contains that an agent should not smooth over. The trait set attached
to this variant includes "Cystic fibrosis" alongside the breast, colorectal, prostate and
thyroid entries. That is a submission artefact of a multi-gene panel report, not a claim that
CHEK2 I157T causes cystic fibrosis, and an agent summarising the trait list without saying so
will produce a sentence no one should read.

## Step 4 · Somatic context

Skipped, and the reason is the branch point in the workflow: the sample type was stated as
germline in the prompt. COSMIC recurrence and OncoKB level do not apply. VEP did return a
colocated COSMIC record (`COSV60417313`, synonym `COSM3693990`) at this position, which is what
a somatic-first pipeline would pick up; it is not evidence for a germline classification.

## Step 5 · Literature, for what the databases did not settle

The databases settled the frequency and failed to settle the classification, so the search is
about penetrance rather than existence.

```bash
curl -s 'https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?db=pubmed&term=CHEK2%5Btiab%5D+AND+(I157T%5Btiab%5D+OR+%22Ile157Thr%22%5Btiab%5D)&retmax=10&sort=relevance&retmode=json'
```

Query as PubMed translated it: `"CHEK2"[Title/Abstract] AND ("I157T"[Title/Abstract] OR
"Ile157Thr"[Title/Abstract])`. **114 hits**, run 6 August 2026, no date filter. The ten most
relevant by PubMed's own ranking, from the `esummary` response:

| PMID | Title | Journal, year |
|---|---|---|
| 40335619 | Predisposition to hematopoietic malignancies by deleterious germline CHEK2 variants | Leukemia, 2025 |
| 36136322 | Differences in Cancer Phenotypes Among Frequent CHEK2 Variants and Implications for Clinical Care—Checking CHEK2 | JAMA Oncology, 2022 |
| 22901170 | The CHEK2 I157T variant and colorectal cancer susceptibility: a systematic review and meta-analysis | Asian Pac J Cancer Prev, 2012 |
| 22799331 | The CHEK2 I157T variant and breast cancer susceptibility: a systematic review and meta-analysis | Asian Pac J Cancer Prev, 2012 |
| 30672594 | Germline BRCA2 K3326X and CHEK2 I157T mutations increase risk for sporadic pancreatic ductal adenocarcinoma | Int J Cancer, 2019 |
| 18834326 | CHEK2 I157T and endometrial cancer | DNA Cell Biol, 2009 |
| 16816021 | CHEK2 I157T associates with familial and sporadic colorectal cancer | J Med Genet, 2006 |
| 38279823 | CHEK2 Founder Variants and Thyroid Cancer Risk | Thyroid, 2024 |
| 36222830 | An updated counseling framework for moderate-penetrance colorectal cancer susceptibility genes | Genet Med, 2022 |
| 27716369 | Patient survival and tumor characteristics associated with CHEK2:p.I157T — findings from the Breast Cancer Association Consortium | Breast Cancer Res, 2016 |

Two of the ten are systematic reviews and one is a counselling framework, so three of the ten
are secondary. The primary consortium study (PMID 27716369) and the phenotype comparison in
JAMA Oncology (PMID 36136322) are the two to read in full; both were retrieved as records here,
neither was read, and this example does not summarise their contents because doing so from the
title is the exact failure `literature-triage` exists to prevent.

## Step 6 · Classify

**Framework: ACMG/AMP 2015, germline, five-point scale.** Not a tier — this is a germline
sample and tiers are for somatic actionability.

The honest output is that the classification cannot be settled here, and the reason is
specific rather than a shrug:

- **BS1 is arguable and it is the crux.** At 2.6 per cent in Finns and 0.2 per cent in
  non-Finnish Europeans, this allele is far too common for a high-penetrance breast cancer
  predisposition allele. Whether BS1 fires depends entirely on the disease-specific threshold
  you set, and the threshold appropriate to a moderate-penetrance risk allele is not the one
  you would use for BRCA1.
- **PP3** is weak and internally inconsistent: SIFT deleterious (0.02), PolyPhen
  possibly_damaging (0.494) on the MANE transcript and benign (0.217) on another.
- **PM2 does not apply.** The allele is present, repeatedly, in gnomAD.
- The curated source **disagrees with itself**, so the skill's rule applies directly: report
  the disagreement rather than computing around it.

The classification is therefore **not determinable on the ACMG five-point scale as a binary
disease allele**, and the more informative statement is the one three submitters reached
independently: this is an established **moderate-penetrance risk allele**, not a pathogenic
variant in the Mendelian sense.

Not determined, listed explicitly: the effect size in this patient's specific family context,
the functional data (not retrieved here), and whether the published risk estimates transfer to her
ancestry, which the prompt did not state.

## Step 7 · Review

Handed to `clinical-translator` with the question the workflow specifies — what would have to be
true for this to change a treatment decision. Not run for this example; the three hostile
readings are demonstrated end to end in
[`05-adversarial-review.md`](05-adversarial-review.md) instead, against an artefact where the
disagreement between reviewers is sharper.

## What this example teaches that the workflow file does not

The workflow says a one-star assertion renders identically to a reviewed consensus. Seeing it is
different: the string ClinVar hands back is `"Conflicting classifications of pathogenicity; risk
factor"`, and if an agent pattern-matches the word "pathogenicity" out of that field — which is
exactly what a JSON-parsing pipeline written in a hurry does — it reports a pathogenic variant to
a 44-year-old woman with a family history. Of the 54 assertions, 34 do say pathogenic or likely
pathogenic; 11 say uncertain; 6 say something that is not on the five-point scale at all; 3
provide no classification.

The second thing is that the review status is not the only field with a trap in it. The popmax
filtering AF is documented to exclude the exact population in which this allele is common, one
substitution has three different protein notations across transcripts, the in-silico predictors
flip between them, and the trait list contains cystic fibrosis. Each of those is a field an
automated report would render without comment.

## Provenance

| Source | Endpoint | Retrieved |
|---|---|---|
| Ensembl VEP | `rest.ensembl.org/vep/human/hgvs/` | 2026-08-06 21:33 UTC |
| ClinVar | `eutils.ncbi.nlm.nih.gov` esearch, esummary, efetch (db=clinvar, id 5591) | 2026-08-06 21:34 UTC |
| gnomAD | `gnomad.broadinstitute.org/api`, dataset `gnomad_r4` | 2026-08-06 21:34 UTC |
| gnomAD FAF documentation | `raw.githubusercontent.com/broadinstitute/gnomad-browser/main/browser/help/topics/faf.md` | 2026-08-06 |
| PubMed | `eutils.ncbi.nlm.nih.gov` esearch, esummary (db=pubmed) | 2026-08-06 21:35 UTC |

ClinVar record version at retrieval: `VCV000005591.136`, last evaluated 2026-06-01, and the
version number moves often enough that you should check it rather than trust this one.
