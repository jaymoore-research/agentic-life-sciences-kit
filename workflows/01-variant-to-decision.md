# Workflow 1 · A variant to a decision

**When you use it.** A variant comes back from a panel and someone asks whether it matters.

**Skills loaded.** `variant-interpretation`, `literature-triage`

**Roughly.** Ten minutes of agent time against half a day by hand, and the half-day version
usually skips the review status.

## The sequence

1. **Resolve it.** Gene, MANE Select transcript, `c.` and `p.`, genomic coordinate with the
   build stated. Refuse to continue on a bare protein change without saying what you assumed.
2. **Population frequency.** gnomAD popmax filtering AF and the ancestry group it came from,
   plus coverage at the site so absence can be interpreted.
3. **Curated clinical assertion.** ClinVar classification with review status in stars, the
   submitter count and any conflict, reported as a conflict rather than a majority.
4. **Somatic context, if somatic.** COSMIC recurrence, hotspot status, OncoKB level and the
   tumour type the level was assigned in.
5. **Literature, only for what the databases did not settle.** A targeted PubMed query for the
   specific variant, not the gene, with the query reported.
6. **Classify,** naming the framework — AMP/ASCO/CAP tier for somatic, ACMG class for germline
   — and listing the criteria that got you there.
7. **Review.** Hand it to `clinical-translator` and ask what would have to be true for this to
   change a treatment decision.

## Where it goes wrong

The database step looks authoritative and is the step that most often misleads, because a
one-star single-submitter assertion renders identically to a reviewed consensus unless the
skill forces the star rating out. Read step 3's output before trusting step 6.

## Stop

If the sample type is unstated, stop at step 1. Somatic and germline are different questions
and the whole workflow branches on the answer.
