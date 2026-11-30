# Example 2 · TYK2, and what a composite score is hiding

Runs [`workflows/02-target-dossier.md`](../workflows/02-target-dossier.md).
Skills loaded: `target-validation`, `literature-triage`, `figure-standards`.

Every number below came from the Open Targets Platform GraphQL API at
`https://api.platform.opentargets.org/api/v4/graphql`, queried on **6 August 2026**. The queries
are given so you can rerun them, and one of them fails in a way worth keeping.

TYK2 was chosen because it is already validated — there is an approved selective drug — so the
example is not about whether the target is real. It is about what the platform's numbers say and
do not say, which is the part that transfers to a target you have not heard of.

## The prompt

> Build me a target dossier for TYK2 per `target-validation`. Small molecule. Use Open Targets
> for the association scores and break the evidence out by source rather than quoting the
> headline number. I want to know which of these associations is carried by genetics and which
> is carried by something else.

## Step 1 · Fix the modality

**Small molecule**, stated in the prompt. That is load-bearing: TYK2 is an intracellular kinase,
so an antibody is off the table, and everything in step 6 below is answered for a small molecule
and would be answered differently for a degrader.

## Step 2 · Human genetics, broken out by source

```graphql
{
  target(ensemblId: "ENSG00000105397") {
    approvedSymbol approvedName biotype
    tractability { modality label value }
    associatedDiseases(page: {index: 0, size: 10}) {
      count
      rows { score datatypeScores { id score } disease { id name } }
    }
  }
}
```

948 associated diseases. The top ten by overall score, with the datatype breakdown exactly as
returned:

| Overall | Disease | EFO/MONDO | genetic_association | literature | clinical | other |
|---|---|---|---|---|---|---|
| 0.754 | rheumatoid arthritis | MONDO_0008383 | 0.931 | 0.824 | 0.990 | |
| 0.747 | immunodeficiency 35 | MONDO_0012682 | 0.864 | 0.041 | — | animal_model 0.604, genetic_literature 0.730 |
| 0.722 | psoriasis | MONDO_0005083 | 0.930 | 0.705 | 0.940 | |
| 0.714 | psoriasis vulgaris | EFO_1001494 | 0.874 | 0.245 | 0.951 | |
| 0.681 | Crohn disease | MONDO_0005011 | 0.801 | 0.152 | 0.917 | |
| 0.671 | psoriatic arthritis | MONDO_0011849 | 0.692 | 0.174 | 0.927 | |
| 0.657 | COVID-19 | MONDO_0100096 | 0.914 | 0.595 | 0.614 | |
| 0.634 | systemic lupus erythematosus | MONDO_0007915 | 0.878 | 0.672 | 0.603 | |
| 0.588 | ulcerative colitis | MONDO_0005101 | **0.052** | 0.227 | 0.949 | |
| 0.580 | atopic eczema | MONDO_0004980 | **absent** | 0.199 | 0.943 | |

**This table is the example.** Ulcerative colitis and psoriatic arthritis have overall scores
within 0.08 of each other, and they are not the same kind of evidence at all: psoriatic
arthritis carries a genetic association score of 0.692, ulcerative colitis carries 0.052, and
atopic eczema has no `genetic_association` entry in the response whatsoever. Both of the bottom
two rows score highly because `clinical` is above 0.94, which means drugs that hit TYK2 are in
or through trials in that indication — that is evidence about a pharmacology programme, not
evidence that TYK2 causes the disease. Rank on the composite and you rank a target's marketing
alongside its biology.

The workflow says not to rank on a composite without showing the components. Here is what that
costs you if you skip it: ulcerative colitis would look like a validated TYK2 indication and it
is, on this evidence, a place where JAK inhibitors have been trialled.

Drilling into Crohn disease for the datasource-level split:

```graphql
{ disease(efoId: "MONDO_0005011") {
    associatedTargets(page:{index:0,size:1}, Bs:["ENSG00000105397"]) {
      rows { score datasourceScores { id score } } } } }
```
```json
{ "score": 0.6813084519034907,
  "datasourceScores": [
    {"id": "clinical_precedence",  "score": 0.9170950295422526},
    {"id": "gwas_credible_sets",   "score": 0.8009155945034299},
    {"id": "europepmc",            "score": 0.15195336071063525} ] }
```

Two-thirds of that association is clinical precedence. The genetics is real and it is the
smaller contributor.

### The query that failed, and why it is in the example

Asking the association endpoint for the underlying GWAS evidence returns rows with almost every
field null:

```graphql
{ disease(efoId:"MONDO_0005011") {
    evidences(ensemblIds:["ENSG00000105397"], datasourceIds:["gwas_credible_sets"], size:6) {
      count rows { score studyId variant{id rsIds} pValueMantissa pValueExponent beta
                   oddsRatio literature publicationYear publicationFirstAuthor studySampleSize } } } }
```
```json
{"score": 0.951324462890625, "studyId": null, "variant": null, "pValueMantissa": null,
 "pValueExponent": null, "beta": null, "oddsRatio": null, "literature": ["36653562"],
 "publicationYear": null, "publicationFirstAuthor": null, "studySampleSize": null}
```

Six rows, all shaped like that. The API answers, the schema validates, and the fields you need
to name a variant are empty. An agent that reports "the strongest genetic evidence for
TYK2–Crohn scores 0.95" has quoted a number it cannot trace to a variant, and that is worse than
no answer because it reads like one. The workflow's instruction — name the strongest single
piece and read it directly — is what catches this.

The route that does work is the variant endpoint. Searching for the coding variant and pulling
its credible sets:

```graphql
{ variant(variantId: "19_10352442_G_C") {
    id chromosome position referenceAllele alternateAllele rsIds hgvsId
    mostSevereConsequence { label }
    transcriptConsequences { transcriptId aminoAcidChange target { approvedSymbol } isEnsemblCanonical }
    credibleSets(page:{index:0,size:200}) {
      count rows { pValueMantissa pValueExponent beta
        study { id traitFromSource nSamples publicationFirstAuthor publicationDate pubmedId } } } } }
```

```json
{"id":"19_10352442_G_C","chromosome":"19","position":10352442,
 "referenceAllele":"G","alternateAllele":"C","rsIds":["rs34536443"],
 "hgvsId":"19:g.10352442G>C","mostSevereConsequence":{"label":"missense_variant"}}
```
```json
{"transcriptId":"ENST00000525621","aminoAcidChange":"P1104A",
 "target":{"approvedSymbol":"TYK2"},"isEnsemblCanonical":true}
```

**185 credible sets** for this one variant, of which 70 carry an immune-mediated trait name by
keyword match over the returned strings. The strongest, sorted by p-value exponent:

| Trait | p | beta | n | Study | PMID |
|---|---|---|---|---|---|
| Psoriasis | 2.63 × 10⁻⁷⁹ | **−0.5082** | 494,544 | GCST90472771, Dand N 2025 | 40021644 |
| Psoriasis | 1.79 × 10⁻⁴¹ | −0.0663 | 44,161 | GCST90019016, Stuart PE 2021 | 34927100 |
| Hypothyroidism | 9.45 × 10⁻³⁵ | −0.1165 | 2,444,128 | GCST90627750, White SL | 41644669 |
| Psoriasis (PheCode 696.4) | 1.26 × 10⁻³⁰ | −0.0145 | 444,751 | GCST90476187, Verma A 2024 | 39024449 |
| Rheumatoid arthritis | 3 × 10⁻²⁹ | not reported | 1,026,690 | GCST90131437, Saevarsdottir S 2022 | 35470158 |
| Autoimmune diseases excl. thyroid | 2.95 × 10⁻²⁸ | −0.1759 | 441,659 | FINNGEN_R12_AUTOIMMUNE_NONTHYROID | 36653562 |
| Systemic lupus erythematosus | 2 × 10⁻²⁵ | not reported | 27,574 | GCST005752, Langefeld CD 2017 | 28714469 |

The single strongest Crohn-specific credible set carrying this variant is
`FINNGEN_R12_RX_CROHN_2NDLINE`, "Second line medication for Crohn's disease", p = 1.07 × 10⁻²⁴,
beta = −0.2797, n = 500,348, PMID 36653562. That the Crohn signal comes through a
*prescription-derived* phenotype in FinnGen rather than a diagnosed-disease GWAS is exactly the
kind of thing the score does not tell you, and it is the sort of detail that decides whether you
believe the association.

## Step 3 · Direction of effect

Every beta in that table is negative. The minor allele at rs34536443, which the same response
annotates as the missense change P1104A on the canonical transcript, *reduces* risk across
psoriasis, hypothyroidism, rheumatoid arthritis and autoimmune disease generally. That it is a
partial loss-of-function allele is the published functional interpretation and was not retrieved
here; what the API supports on its own is the sign and the consequence class. A small-molecule
inhibitor pushes in the same direction as the protective allele, so the modality matches the
genetics. This is the check the workflow puts at step 3, and it is the one that would have
killed the programme if the sign had gone the other way.

Constraint, from the same target query:

```json
[{"constraintType":"lof","score":1.5716e-07,"exp":122.43,"obs":62,
  "oe":0.5064,"oeLower":0.4120,"oeUpper":0.6260}]
```

LoF observed/expected 0.51 with an upper bound of 0.63, and a pLI of essentially zero. TYK2
tolerates loss-of-function variation in the population, which is the best available read on
chronic inhibition and it is reassuring — with the caveat below.

## Step 4 · Dependency

```json
{"isEssential": false}
```
DepMap, aggregated across 29 tissues and **1,258 screens**: median gene effect **+0.069**, range
−0.748 to +1.470, 10 screens below −0.5, **none below −1.0**.

TYK2 is not a dependency in any cell line in DepMap, and it is nevertheless a validated,
drugged target. That is the correction the workflow's step 4 needs: pan-essentiality is a
toxicity finding, and the absence of a dependency is not a target-validation finding either,
because a mechanism that operates through immune signalling between cells cannot show up in a
cell-autonomous proliferation screen. Reporting "DepMap: no dependency" as a negative for TYK2
would be a category error, and an agent will make it unless the modality and the mechanism are
fixed first.

## Step 5 · Expression specificity

Open Targets returns **1,457 baseline expression rows** for TYK2 from three sources, and the
first 300 of them come back as 268 rows of Tabula Sapiens, 12 of PRIDE and 11 of GTEx — in three
different units:

| Tissue | Cell type | Median | Unit | Source |
|---|---|---|---|---|
| cerebral cortex | — | 25,195.4 | PPB (iBAQ) | PRIDE |
| breast | — | 20,213.0 | PPB (iBAQ) | PRIDE |
| aorta | — | 10,254.0 | PPB (iBAQ) | PRIDE |
| right lobe of liver | — | 26.5 | TPM | GTEx |
| heart | neutrophil | 65.2 | CPM (pseudobulk) | Tabula Sapiens |
| heart | regular atrial cardiomyocyte | 54.1 | CPM (pseudobulk) | Tabula Sapiens |
| heart | ventricular cardiac muscle cell | 24.0 | CPM (pseudobulk) | Tabula Sapiens |
| heart | erythrocyte | 0 | CPM (pseudobulk) | Tabula Sapiens |

Sorting those together, as the default ordering does, is meaningless: iBAQ parts-per-billion,
TPM and pseudobulk CPM are not on the same scale, so "cerebral cortex is the highest-expressing
tissue" is an artefact of mixing units. This is the concrete form of the workflow's warning that
step 5 produces impressive-looking output. It looks like a ranked tissue atlas and it is three
atlases stacked.

Read within Tabula Sapiens alone, the heart signal is mostly immune and endothelial cells
resident in the tissue — neutrophils at 65.2, monocytes at 60.7, macrophages at 46.9 — with
cardiomyocytes lower and erythrocytes at zero. That is a different safety statement from "TYK2
is expressed in heart", and only the cell-type resolution makes it visible.

`safetyLiabilities` came back as an empty array. Absence of a curated liability is not absence of
a liability.

## Step 6 · Tractability, for a small molecule

Straight from the `tractability` field:

| Modality | Bucket | Value |
|---|---|---|
| SM | Approved Drug | **true** |
| SM | Structure with Ligand | true |
| SM | High-Quality Ligand | true |
| SM | High-Quality Pocket | false |
| SM | Med-Quality Pocket | true |
| SM | Druggable Family | true |
| AB | any clinical bucket | false |
| PR (degrader) | Small Molecule Binder | true |
| PR | Half-life Data | true |
| PR | Database Ubiquitination | true |

Tractable, with an approved drug. Note the antibody column is false throughout, which is the
mechanical version of the point in step 1: had the modality not been fixed, an agent reading the
`AB` rows would have concluded the target was untractable.

## Step 7 · Competition

`drugAndClinicalCandidates` returns **17** drugs annotated against TYK2:

| Drug | Max stage | Indications (first few) |
|---|---|---|
| DEUCRAVACITINIB | APPROVAL | psoriasis vulgaris, psoriasis, pustular psoriasis |
| DELGOCITINIB | APPROVAL | atopic eczema, eczematoid dermatitis |
| TOFACITINIB / TOFACITINIB CITRATE | APPROVAL | RA, psoriatic arthritis, ulcerative colitis |
| UPADACITINIB (+ hemihydrate) | APPROVAL | RA, atopic eczema, ulcerative colitis, Crohn |
| FILGOTINIB (+ maleate) | APPROVAL | RA, ulcerative colitis, Crohn |
| RUXOLITINIB | APPROVAL | myelofibrosis, essential thrombocythemia |
| DEURUXOLITINIB PHOSPHATE | APPROVAL | alopecia areata |
| BREPOCITINIB | PHASE_3 | dermatomyositis, psoriasis vulgaris, asthma |
| PEFICITINIB | PHASE_3 | RA, psoriasis vulgaris, ulcerative colitis |
| IZENCITINIB | PHASE_2_3 | ulcerative colitis, Crohn disease |
| CERDULATINIB | PHASE_2_3 | T-cell and B-cell NHL, vitiligo |
| ROPSACITINIB, GUSACITINIB, NEZULCITINIB | PHASE_2 | psoriasis, atopic eczema, COVID-19 |

Seventeen looks like a crowded field and it is not seventeen TYK2 programmes. Tofacitinib,
upadacitinib, filgotinib and ruxolitinib are JAK inhibitors with activity across the family;
they appear here because the mechanism annotation includes TYK2, not because anyone developed
them as TYK2 drugs. The genuinely TYK2-selective entry in this list is deucravacitinib, an
allosteric pseudokinase-domain binder. The competitive read is therefore "one approved selective
drug and a crowded pan-JAK class", which is a different sentence from "seventeen competitors",
and no field in the response tells you which is which — you have to know the pharmacology.

## Step 8 · Fan out for review

Not run here. The three hostile readings are demonstrated end to end in
[`05-adversarial-review.md`](05-adversarial-review.md).

## Step 9 · The figure

Not produced here, because `figure-standards` requires the caption to state the finding and the
finding this dossier produces is a comparison between evidence types rather than a measurement.
The figure that would earn its place is the datatype-score breakdown from step 2 as a stacked
bar across the ten diseases, captioned with the ulcerative colitis result: *TYK2 disease
associations decompose into genetics and clinical precedence; ulcerative colitis scores 0.588
overall on a genetic association score of 0.052.*

## The assessment

- **Target and modality.** TYK2 (ENSG00000105397), small molecule.
- **Strongest single piece of genetic evidence.** rs34536443 (TYK2 P1104A, `ENST00000525621`),
  psoriasis, p = 2.63 × 10⁻⁷⁹, beta = −0.508, n = 494,544, GCST90472771, PMID 40021644.
- **Direction.** Loss of function is protective across seven immune-mediated traits; inhibition
  matches.
- **Dependency.** Not a dependency: median DepMap gene effect +0.069 over 1,258 screens. Not a
  negative, because the mechanism is not cell-autonomous.
- **Expression.** Broad, and the platform's atlas mixes three unit systems, so the ranking as
  presented is not usable. Heart expression is largely in resident immune cells.
- **Tractability.** Approved drug, high-quality ligand, medium-quality pocket. Antibody
  unavailable.
- **Competition.** One approved selective agent (deucravacitinib); the other sixteen entries are
  mostly pan-JAK.

**The three things that would most change this.** First, whether the P1104A protective effect
holds in the specific indication being proposed rather than in psoriasis, since the Crohn signal
comes from a prescription-proxy phenotype. Second, whether selective TYK2 inhibition separates
from pan-JAK on the safety endpoints that constrain the class. Third, the cell-type expression
in the target tissue, which the aggregate atlas cannot answer.

## What this example teaches that the workflow file does not

The workflow says expression is the weakest evidence and the most cited. What it cannot show you
is that the platform hands back a composite score with the weak evidence and the strong evidence
already blended, and that two diseases eight-hundredths of a point apart can differ by a factor
of thirteen in genetic support. The breakdown is one extra field in the query and it changes the
answer.

It also cannot show you that the API will return well-formed rows of nulls. `studyId: null,
variant: null, pValueMantissa: null` with a real score attached is the failure mode you should
expect from a maturing GraphQL schema, and the discipline of naming the strongest single piece
of evidence is what surfaces it, because an agent that only ever quotes scores does not notice.

## Provenance

| Query | Endpoint | Retrieved |
|---|---|---|
| Target profile, tractability, associations | `api.platform.opentargets.org/api/v4/graphql` | 2026-08-06 21:35 UTC |
| Crohn datasource breakdown | same | 2026-08-06 21:35 UTC |
| `evidences(gwas_credible_sets)` — returned nulls | same | 2026-08-06 21:36 UTC |
| Variant 19_10352442_G_C credible sets | same | 2026-08-06 21:37 UTC |
| DepMap, constraint, expression, drugs | same | 2026-08-06 21:42 UTC |

Every query above was re-run at 22:18 UTC on the same day and returned identical values: 948
associated diseases with the same ten rows and the same datatype breakdown, 185 credible sets with
the same top hit, DepMap median +0.069 over 1,258 screens, 1,457 expression rows, 17 drugs, and
the `gwas_credible_sets` evidence query still returning nulls. Nothing here is from a stale
schema — all of it came from one version of the API within a single hour.

To be precise about what happened with the schema, because an earlier draft of this file
overstated it: the API did not change under me. My first queries used field names that do not
exist in the current schema — `expressions` and `knownDrugs` on the `Target` type, which are now
`baselineExpression` and `drugAndClinicalCandidates` with different pagination arguments — and I
found the current names by introspection. Those queries returned errors and no data, so no number
in this file comes from them. If a query here fails, introspect first with
`{__type(name:"Target"){fields{name}}}` rather than assuming the field is missing data.
