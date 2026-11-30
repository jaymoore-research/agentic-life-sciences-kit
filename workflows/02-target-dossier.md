# Workflow 2 · A target dossier from a gene symbol

**When you use it.** Someone proposes a target and you have a week to say whether it is worth
a programme. This gets you to the first honest opinion in an afternoon.

**Skills loaded.** `target-validation`, `literature-triage`, `figure-standards`

## The sequence

1. **Fix the modality first.** Small molecule, antibody, degrader, ADC or oligonucleotide. The
   whole assessment changes and an unstated assumption here invalidates everything downstream.
2. **Human genetics.** Open Targets association scores with the evidence broken out by source,
   then the strongest single piece named and read directly rather than taken from the score.
3. **Direction of effect.** Does loss or gain drive the disease, and does the modality push the
   right way? A degrader for a target whose loss causes the phenotype is the wrong tool.
4. **Dependency.** DepMap, and specifically whether the dependency is lineage-selective or
   pan-essential. Pan-essential is a toxicity finding, not a target.
5. **Expression specificity.** Tumour versus the normal tissue atlas, flagging heart, liver,
   marrow and CNS.
6. **Tractability** for the modality fixed in step 1, with the structural or precedent evidence.
7. **Competition.** What is clinical against this target, at what stage, and who owns it.
8. **Fan out for review.** `clinical-translator` on whether it reaches a patient,
   `adversarial-statistician` on whether the genetic evidence supports the causal claim.
9. **One figure** per `figure-standards`, with the caption stating the verdict.

## Where it goes wrong

Steps 2 and 5 both produce impressive-looking output and only one of them is evidence.
Expression is the weakest common form of target support and the most cited; if the dossier ends
up resting on step 5, the target is unvalidated rather than weakly validated, and it should say
so in those words.

## Output

Two pages: the assessment, and the three things that would most change it.
