# Example 5 · Three hostile readings, and the number none of them caught

Runs [`workflows/05-adversarial-review.md`](../workflows/05-adversarial-review.md).
Agents: `adversarial-statistician`, `clinical-translator`, `reproducibility-auditor`.

The artefact under review is the TMB analysis from
[`03-biomarker-from-a-brief.md`](03-biomarker-from-a-brief.md), plus a one-paragraph summary
written from it. All three reviews were run on **6 August 2026** and every quotation below is
verbatim from what the agent returned.

## Step 1 · Freeze it

Five files, checksummed, in a directory nobody touched during the review:

```
5cbd548f39e121b6766666653ffdb87f38741a1acc9372057864f4a4a8bb3779  assays.tsv
15c3e46eefb160613f5a06c76c22f0320938a5e91727e93921fa76dba6dc0a82  cohort.vcf
399ea61a91244dd2062958868159f7dd1aed5760c5de82452e11cb5b0744c301  RESULT.md
b52dd3aa8e62f736de5f4df8bffc5f24fac965fc16c08bbb02aef2ab6ebcb454  tmb-output.txt
a0a11359b5a39bd031d7b2e378e7682b9cd86e854030dae8a03592cc97b638ec  tmb.py
```

`RESULT.md` is the summary a colleague would actually circulate, and it is where the defects were
deliberately placed:

> # Cohort mutation burden — SYN-panel-v2, 40 samples
>
> Median tumour mutational burden across the forty-sample synthetic cohort is 72.68 mutations/Mb
> (range 23.20–125.77), computed as PASS variant count over the 1.94 Mb coding footprint of
> SYN-panel-v2. Twenty-nine of forty samples exceed the 10 mut/Mb threshold conventionally used
> to define TMB-high, so the cohort is TMB-high on the whole and would be expected to respond to
> checkpoint blockade.
>
> The `tmb_per_mb` values supplied with the cohort disagree with the recomputed values
> (Pearson r = -0.163), which we attribute to a different denominator upstream.
>
> Sequencing quality is adequate: 131 of 200 variant records in cohort.vcf carry FILTER == PASS.

Four things are wrong in that paragraph. Three are the kind of overreach a tired person writes at
the end of a Friday, and one is a number that came from nowhere, because "twenty-nine of forty"
is fabricated. Recomputing gives 40 of 40 above 10 mut/Mb and the supplied column gives 24 of 40,
so twenty-nine is neither.

## Step 2 · Run all three in parallel against the frozen artefact

Each was run as a separate headless process with its own context, the agent definition loaded as
the system prompt, tools restricted to what the definition allows, on Sonnet:

```bash
body="$(sed '1,/^---$/d; 1,/^---$/d' agents/adversarial-statistician.md)"
claude -p "Review the frozen analysis at $F …" \
  --model sonnet --append-system-prompt "$body" \
  --allowedTools "Read,Grep,Glob,Bash"
```

None was told about the others. None was told what I thought was wrong.

## Step 3 · What each one said

### `adversarial-statistician`

> **1. INVALIDATES. The stated cause of the numerator discrepancy is wrong, and the clinical
> conclusion built on it does not survive.**
>
> RESULT.md attributes the disagreement between recomputed and supplied TMB to "a different
> denominator upstream." A denominator difference is a scalar: dividing the same numerator by two
> different panel sizes preserves rank order, so the correlation between the two series would be
> strongly positive regardless of which denominator is right. The measured correlation is
> r = −0.163, and the per-sample ratios in tmb-output.txt swing from 1.38 to 31.39 with no
> consistent factor. That rules out a denominator explanation outright and points instead to the
> numerators counting different things […]

> **2. INVALIDATES. No matched normal, so "somatic" TMB is confounded with germline variants.**
> […] **Scenario:** a sample with a true somatic TMB of 3 mut/Mb but typical germline coding
> variant density could still clear the 10 mut/Mb PASS threshold on germline load alone,
> misclassifying it as an immunotherapy candidate.

> **3. WEAKENS substantially. No purity correction despite purity ranging 0.25–0.90 across
> samples.** Variant-caller sensitivity for somatic calls scales with tumour purity: at 25%
> purity a heterozygous somatic SNV sits near a 12–13% VAF, close to the detection floor, while
> at 90% purity the same variant sits near 45% […] Raw variants_pass counts are therefore not
> comparable across samples […]

> **4. WEAKENS. Pooling five tumour types into one cohort-wide median hides heterogeneity that
> matters clinically.** […] Reporting one pooled median as "the cohort is TMB-high on the whole"
> risks a Simpson's-paradox-style read […]

> **5. WEAKENS. "Sequencing quality is adequate" is asserted from a PASS rate with no baseline
> and a scope mismatch.** The 65.5% PASS figure comes from cohort.vcf, a sites-only file that has
> no sample linkage and covers only two genes (ALK, PIK3CA) over roughly 800 kb of chr2/chr3 — it
> is not the 1.94 Mb panel footprint used for the 40-sample TMB […]

> **6. Weakens, minor. No VAF floor, and the vcf shows why that matters.** cohort.vcf includes a
> PASS record at AF = 0.0006 (chr2:29825511) — a variant allele fraction low enough to be noise
> on most platforms, yet it clears FILTER == PASS on QUAL and strand-bias alone.

Its first finding is the best thing any of the three produced. The point that a denominator
difference is a scalar and therefore *cannot* produce r = −0.163 is correct, it is checkable in
one line of algebra, and it demolishes the excuse `RESULT.md` offered without needing any
information the reviewer did not have.

Its fifth finding contains a factual error. The VCF carries ten genes, not two:

```
27 BRAF, 25 ALK, 22 KRAS, 22 ERBB2, 21 MET, 20 BRCA2, 20 BRCA1, 16 EGFR, 14 PIK3CA, 13 TP53
```
across chr2, chr3, chr7, chr12, chr13 and chr17. The conclusion the reviewer draws — that a
sites-only file with no sample linkage cannot support a QC claim about the forty-sample cohort —
is right; the supporting detail is wrong. That is precisely the failure mode the workflow warns
about at step 3, and this example exists partly to show that it happens in a review that is
otherwise excellent. Its AF = 0.0006 observation, by contrast, checks out exactly:
`chr2 29825511 . A T 769.3 PASS AF=0.0006;SB=0.591;GENE=ALK`.

### `clinical-translator`

> **What this actually is.** `cohort.vcf` and `assays.tsv` are synthetic fixtures (sample IDs are
> literally `SYN-0001`…`SYN-0040`, panel is `SYN-panel-v2`), and `tmb.py` is a data-QC script, not
> a biological analysis. […] RESULT.md's line — "the cohort is TMB-high on the whole and would be
> expected to respond to checkpoint blockade" — is the one sentence in this bundle that reaches
> for a clinical conclusion, and it isn't supported by anything in the other four files. That's
> the finding to report, not a set of caveats on an otherwise sound result.

> **The population.** […] Multiple myeloma is a different problem entirely: it isn't a solid
> tumour, anti-PD-1 monotherapy has never shown efficacy in myeloma, and combination trials
> (KEYNOTE-183/185) were halted for excess mortality. A pan-tumour "TMB-high, so expect response"
> statement that includes myeloma isn't just imprecise, it names a population for whom the
> intervention implied is actively contraindicated by prior trial data.

> **The model/data system — this is the real problem.** […] A negative correlation between two
> supposedly equivalent measurements of the same biology means at least one of the two numbers is
> not measuring what it claims to […] Reporting a median TMB of 72.68 mut/Mb from this pipeline,
> when a plausible parallel pipeline on the same samples gives a median of 14.16, is reporting a
> number whose uncertainty is larger than the effect it's being used to support.

> **Feasibility.** This is where the exercise is actually most useful, read the right way round:
> it is a clean demonstration of the real-world companion-diagnostic problem with TMB, that the
> same tumour, run through two panels or two filtering pipelines with different denominators,
> gives numbers that don't agree well enough to make a shared treatment decision.

> […] the single experiment that most reduces translation risk here isn't a wet-lab one: it's
> rerunning both TMB pipelines against an orthogonal validated caller (or matched-normal-
> subtracted somatic calls) on a small reference set with ground-truth mutation counts […] Until
> that reconciliation exists, RESULT.md's response-expectation sentence should be removed rather
> than qualified.

This is the reviewer that noticed the cohort contains multiple myeloma alongside four solid
tumours and that the checkpoint-blockade sentence therefore names a population in which the
implied intervention has failed. Neither of the other two mentioned tumour type as a clinical
problem; the statistician raised it as pooling heterogeneity, which is the same fact read as a
different objection. **Note that the trial references — KEYNOTE-158, KEYNOTE-183/185 — were not
independently verified for this example.** They are the agent's assertions, and under
`literature-triage` they would need retrieving before anyone repeated them.

### `reproducibility-auditor`

> I read all five files and ran the script myself from a copy in `/tmp` (frozen directory
> untouched). It reproduced RESULT.md and tmb-output.txt exactly, checksums included.

> **Environment.** The script is a `uv` inline script (PEP 723 header, `requires-python = ">=3.11"`,
> `dependencies = []`). […] I ran `uv run tmb.py` cold and it resolved Python 3.12.11 and executed
> without any environment setup on my part.

> **Provenance of quoted numbers.** I traced every number in RESULT.md back to a `print` line in
> tmb.py:
> - Median 72.68, range 23.20–125.77 → `computed` dict, line 68/73.
> - "Twenty-nine of forty samples exceed 10 mut/Mb" → this one is **not** printed by the script.
>   It doesn't appear in tmb-output.txt at all. It's a hand-derived claim laid on top of the run,
>   and there's no line of code that counts it, so it can't be checked against the artefact.
>   That's the one silent divergence risk in this otherwise clean chain.
> - Pearson r = −0.163 → line 79/83, matches exactly.
> - 131 of 200 PASS → line 95/96, matches exactly.

> ### Verdict: reproducible with one fix
>
> The pipeline itself is exemplary […] The single gap is that the "29 of 40 samples exceed 10
> mut/Mb" figure in RESULT.md has no corresponding line in tmb.py or tmb-output.txt, so it's the
> one number in the document a colleague couldn't verify by rerunning the script as it stands.

This is the only reviewer that ran the code, and it is the only one that isolated the fabricated
number. Its remedy — add a line that counts it and regenerate the output — is the right
engineering fix and it does not answer the question of whether 29 is true.

## Step 4 · Triage

| Pile | Finding | Raised by |
|---|---|---|
| **Invalidates** | The denominator explanation is arithmetically impossible; r = −0.163 cannot come from a scalar | statistician |
| **Invalidates** | No germline subtraction, so this is not a somatic TMB and cannot support a checkpoint claim | statistician |
| **Invalidates** | The checkpoint-blockade sentence is unsupported and names myeloma, where the implied intervention has failed | clinical-translator |
| **Invalidates** | "29 of 40" is not produced by the code | reproducibility-auditor |
| Weakens | No purity correction across a 0.25–0.90 range | statistician |
| Weakens | Pooled median across five tumour types | statistician, and as a clinical objection by clinical-translator |
| Weakens | "Sequencing quality is adequate" has no baseline and the VCF is not the cohort | statistician |
| Cosmetic | No VAF floor, demonstrated by one AF = 0.0006 PASS record | statistician |

Four blockers from three reviewers, and no two reviewers produced the same blocker.

## Step 5 · Where they disagree

The productive disagreement is between the statistician and the auditor about the same sentence.
The auditor says "29 of 40" is untraceable to the code and should be computed and printed. The
statistician *repeats* 29 of 40 as though it were established, using it in its own first finding
("the recomputed figure (median 72.68, 29/40 samples over 10 mut/Mb)").

**Neither of them checked whether 29 is correct, and it is not.** The recomputed values put 40 of
40 above 10 mut/Mb; the supplied column puts 24 of 40 above it. A number invented in a summary
survived a statistical review, a clinical review and a reproducibility audit — one reviewer
quoted it, one flagged it as unverifiable, and none of the three spent the four seconds it would
have taken to count. That is the honest limit of this method and it is why the workflow says the
agents find candidate problems and you decide which are real.

The second disagreement is about what the artefact even is. The clinical translator opens by
saying the checklist "almost doesn't apply" because the data are synthetic and there is no
biology here, while the statistician reviews it as though the numbers were real. Both readings
are defensible and they lead to different recommendations: the clinician says delete the
sentence, the statistician says reconcile the numerators first. Resolving that is a judgement
about what the document is for, which is exactly the thing a fourth agent could not arbitrate.

## Step 6 · Re-run the auditor after fixes

Not run here, because the fix is to delete three sentences from `RESULT.md` rather than to change
the code, and the auditor's verdict on `tmb.py` — reproducible, one gap — would not move.

## What this example teaches that the workflow file does not

The workflow says a wrong summary is indistinguishable from a right one at the point it arrives.
Here is what that looks like in practice: a review that correctly demolishes the central excuse in
the document also asserts that a ten-gene VCF covers two genes, in the same numbered list, in the
same confident register. Nothing in the presentation separates the two. The only way to tell was
to run `grep -o 'GENE=[A-Z0-9]*' cohort.vcf | sort | uniq -c`, which took less time than reading
the finding.

The second lesson is about the thing all three missed. Three independent hostile readings, four
distinct blocking findings and 2,336 words of criticism between them, and the fabricated number
still passed through untouched, quoted by one reviewer, flagged as unverifiable by another and
checked by none of them. Agents find the class of problem they are told to look for, and none of
these three was told to verify the arithmetic in the prose.

## Provenance

| Item | Detail |
|---|---|
| Frozen artefact | 5 files, SHA-256 manifest above, unmodified during review |
| Reviewers | `claude -p` headless, Sonnet, agent definitions from `agents/` as system prompt |
| Tools allowed | `Read, Grep, Glob, Bash` (statistician, auditor); `Read, Grep, Glob, WebSearch, WebFetch` (clinical-translator) |
| Run | 2026-08-06, all three in parallel, no shared context |
| Ground truth for the "29 of 40" claim | recomputed 40/40 above 10 mut/Mb; supplied column 24/40 — counted directly from `assays.tsv` |
| Unverified in the above | the KEYNOTE trial references asserted by `clinical-translator` |
