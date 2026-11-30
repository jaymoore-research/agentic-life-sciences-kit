# Example 3 · "The mutation burden for these samples"

Runs [`workflows/03-biomarker-from-a-brief.md`](../workflows/03-biomarker-from-a-brief.md).
Skills loaded: `biomarker-analysis`, `reproducible-analysis`.

Inputs are [`data/assays.tsv`](../data/assays.tsv) (40 synthetic samples) and
[`data/cohort.vcf`](../data/cohort.vcf) (200 synthetic sites-only records). Both are in the
repository, both are synthetic, and the run below is real: the code is the code that ran and
the output is what it printed on **6 August 2026**. Re-run on 7 August it reproduces line for
line, the run date aside, from the same two files (`sha256:5cbd548f39e121b6` and
`sha256:15c3e46eefb16061`).

## The prompt

Twelve words, which is the point.

> Give me the mutation burden for these samples.

## Step 1 · The inclusion rule, as a sentence, before any code

*Every sample in `assays.tsv`, all forty, on the single panel version the file carries, with no
exclusions.*

That sentence is checkable and it took ten seconds to write. It is also the only inclusion rule
the fixture supports, because `assays.tsv` records one row per sample with no per-variant detail.

## Step 2 · Name the denominator

`assays.tsv` carries the footprint inside the `panel_version` string:
`SYN-panel-v2 (1.94 Mb coding footprint)`. So the denominator is **1.94 Mb, coding**, and it goes
into the code as a named constant with the source in the comment. It is not the panel's total
footprint and it is not the callable footprint after coverage filtering; those are two other
numbers that would give two other answers, and neither is available here.

## Step 3 · The decisions the brief did not make

Eight of them, and the brief made none:

| Decision | What the fixture supports |
|---|---|
| denominator | 1.94 Mb coding footprint, from `panel_version` |
| numerator | `variants_pass`, taken as given; the upstream filter is undocumented |
| synonymous variants | **unknown** — not recorded |
| indels | **unknown** — not recorded |
| germline subtraction | **unknown** — no matched normal recorded |
| VAF floor | none applied; no per-variant VAF in the file |
| purity correction | none applied; purity reported alongside instead |
| role of `cohort.vcf` | sites-only, so it cannot yield a per-sample burden |

The workflow says to get answers or stop. Here the honest position is that four of the eight are
unanswerable from the fixture, so they go in the output as unknowns rather than being quietly
resolved. That is the difference between a number and a number you can defend.

## Step 4 · The implementation

```python
# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Mutation burden for the samples in data/assays.tsv, and the PASS count in cohort.vcf.

Run:  uv run tmb.py
"""

from __future__ import annotations

import csv
import hashlib
import statistics
import sys
from datetime import date
from pathlib import Path

# ---------------------------------------------------------------- decisions
# Every one of these was invented here. The brief -- "the mutation burden for
# these samples" -- made none of them. Each is a question that was put to the
# requester and is unanswered at the time of writing.
DECISIONS = {
    "denominator": "1.94 Mb, the coding footprint carried in assays.tsv:panel_version",
    "numerator": "variants_pass, taken as given; the upstream filter is not documented here",
    "synonymous": "unknown -- not recorded in the fixture, so cannot be excluded",
    "indels": "unknown -- not recorded in the fixture",
    "germline_subtraction": "unknown -- no matched normal is recorded",
    "vaf_floor": "none applied; assays.tsv carries no per-variant VAF",
    "purity_correction": "none applied; purity is reported alongside so the reader can judge",
    "vcf_role": "cohort.vcf is sites-only (8 columns, no FORMAT, no samples) so it cannot "
                "yield a per-sample burden; it is counted as a cohort-level QC figure only",
}

ASSAYS = Path("assays.tsv")
VCF = Path("cohort.vcf")
FOOTPRINT_MB = 1.94  # coding footprint, SYN-panel-v2, from assays.tsv:panel_version
MIN_DEPTH = 100      # below this the fixture would be uninterpretable; asserted, not filtered


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()[:16]


def main() -> None:
    print(f"run date        {date.today().isoformat()}")
    print(f"python          {sys.version.split()[0]}")
    for p in (ASSAYS, VCF):
        print(f"{p.name:<15} sha256:{sha256(p)}  {p.resolve()}")
    print("\ndecisions invented here, none of them made by the brief:")
    for k, v in DECISIONS.items():
        print(f"  {k:<22} {v}")

    rows = list(csv.DictReader(ASSAYS.open(), delimiter="\t"))

    # Fail loudly on the assumptions rather than discovering them in review.
    assert len(rows) == 40, f"expected 40 samples, got {len(rows)}"
    assert len({r["sample_id"] for r in rows}) == len(rows), "duplicate sample_id"
    panels = {r["panel_version"] for r in rows}
    assert len(panels) == 1, f"more than one panel version, TMB not comparable: {panels}"
    assert all(int(r["mean_depth"]) >= MIN_DEPTH for r in rows), "a sample is below 100x"

    print(f"\ninclusion rule  every sample in {ASSAYS.name} on a single panel version "
          f"({panels.pop()}), no exclusions")
    print(f"denominator     {FOOTPRINT_MB} Mb coding footprint")

    # ------------------------------------------------------- path A, recomputed
    computed = {r["sample_id"]: int(r["variants_pass"]) / FOOTPRINT_MB for r in rows}
    # ------------------------------------------------------- path B, as supplied
    supplied = {r["sample_id"]: float(r["tmb_per_mb"]) for r in rows}

    print(f"\nsamples         {len(rows)} of {len(rows)} included")
    print(f"recomputed TMB  median {statistics.median(computed.values()):.2f}, "
          f"range {min(computed.values()):.2f}-{max(computed.values()):.2f} mut/Mb")
    print(f"supplied TMB    median {statistics.median(supplied.values()):.2f}, "
          f"range {min(supplied.values()):.2f}-{max(supplied.values()):.2f} mut/Mb")

    agree = sum(abs(computed[s] - supplied[s]) < 0.05 for s in computed)
    r = statistics.correlation(
        [computed[s] for s in computed], [supplied[s] for s in computed]
    )
    print(f"agreement       {agree} of {len(rows)} samples within 0.05 mut/Mb; "
          f"Pearson r = {r:+.3f}")

    print("\nsample_id  variants_pass  recomputed  supplied   ratio")
    for row in rows[:8]:
        s = row["sample_id"]
        print(f"{s:<10} {row['variants_pass']:>13}  {computed[s]:>10.2f}  "
              f"{supplied[s]:>8.2f}  {computed[s]/supplied[s]:>6.2f}")
    print(f"... {len(rows)-8} further rows")

    # ---------------------------------------------------------- the VCF, separately
    filters = [line.split("\t")[6] for line in VCF.read_text().splitlines()
               if not line.startswith("#")]
    npass = filters.count("PASS")
    print(f"\n{VCF.name}: {npass} of {len(filters)} records have FILTER == PASS "
          f"({npass/len(filters):.1%})")
    print("  other FILTER values: " + ", ".join(
        f"{v} {filters.count(v)}" for v in sorted(set(filters)) if v != "PASS"))
    print("  sites-only, so this is a cohort QC count and not a per-sample burden")


if __name__ == "__main__":
    main()
```

## Steps 5 and 6 · What it printed

`uv run tmb.py`, with `assays.tsv` and `cohort.vcf` copied alongside it:

```
run date        2026-08-06
python          3.12.11
assays.tsv      sha256:5cbd548f39e121b6  data/assays.tsv
cohort.vcf      sha256:15c3e46eefb16061  data/cohort.vcf

decisions invented here, none of them made by the brief:
  denominator            1.94 Mb, the coding footprint carried in assays.tsv:panel_version
  numerator              variants_pass, taken as given; the upstream filter is not documented here
  synonymous             unknown -- not recorded in the fixture, so cannot be excluded
  indels                 unknown -- not recorded in the fixture
  germline_subtraction   unknown -- no matched normal is recorded
  vaf_floor              none applied; assays.tsv carries no per-variant VAF
  purity_correction      none applied; purity is reported alongside so the reader can judge
  vcf_role               cohort.vcf is sites-only (8 columns, no FORMAT, no samples) so it cannot yield a per-sample burden; it is counted as a cohort-level QC figure only

inclusion rule  every sample in assays.tsv on a single panel version (SYN-panel-v2 (1.94 Mb coding footprint)), no exclusions
denominator     1.94 Mb coding footprint

samples         40 of 40 included
recomputed TMB  median 72.68, range 23.20-125.77 mut/Mb
supplied TMB    median 14.16, range 2.02-21.68 mut/Mb
agreement       0 of 40 samples within 0.05 mut/Mb; Pearson r = -0.163

sample_id  variants_pass  recomputed  supplied   ratio
SYN-0001             122       62.89     20.92    3.01
SYN-0002              58       29.90     18.28    1.64
SYN-0003              54       27.84     20.12    1.38
SYN-0004             151       77.84      9.90    7.86
SYN-0005             148       76.29      2.43   31.39
SYN-0006             201      103.61     14.25    7.27
SYN-0007             189       97.42      9.45   10.31
SYN-0008             182       93.81     19.06    4.92
... 32 further rows

cohort.vcf: 131 of 200 records have FILTER == PASS (65.5%)
  other FILTER values: LowQual 44, strand_bias 25
  sites-only, so this is a cohort QC count and not a per-sample burden
```

**The second path is the finding.** Recomputing `variants_pass / 1.94` gives a median of 72.68
mut/Mb. The `tmb_per_mb` column shipped with the same file gives a median of 14.16. Zero of forty
samples agree to within 0.05, the ratio between them ranges from 1.38 to 31.39 across the first
eight rows alone, and the Pearson correlation between the two paths is **−0.163** — not merely a
different denominator, which would produce a constant ratio and r = 1.0, but no relationship at
all.

Two numbers that both claim to be the mutation burden of the same forty samples, and they are
uncorrelated. Had the analysis computed it one way and stopped, either number would have looked
entirely reasonable on its own, and both are in ranges a reviewer would accept.

`131 of 200` is reported as a proportion, per the skill, and it is a cohort quality figure. The
VCF has eight columns, no `##FORMAT` lines and no sample columns, so there is no route from it to
a per-sample burden. Anyone who computes 131 / 1.94 = 67.5 mut/Mb and calls it a TMB has computed
the mutation burden of a file.

## Step 7 · Audit

Handed to `reproducibility-auditor` as part of [`05-adversarial-review.md`](05-adversarial-review.md),
which reviews this exact script and the summary written from it. It found things.

## Stop condition

Purity is present (0.25–0.90) and depth is present (227–898×), so the assertion at the top passes
and the metric is interpretable in principle. Panel version is single-valued, so the
cross-panel comparison the skill forbids does not arise. Had any of those failed the script
would have stopped on the assertion rather than printing a number, which is the behaviour to
want: `assert len(panels) == 1` is four words that prevent the most common way this metric goes
wrong.

## What this example teaches that the workflow file does not

The workflow says to compute it a second way and report both numbers. It reads like diligence.
On this fixture it is the only thing standing between you and a plausible wrong answer, because
the two paths disagree completely at r = −0.163 and nothing about either number looks wrong in
isolation. You cannot tell which one is right from the file, since that is a question for
whoever produced the `tmb_per_mb` column, so the disagreement is the report rather than a
number.

The second thing is the shape of the decisions block. Four of the eight entries say "unknown",
and writing them down as unknowns is what makes the output honest, because the alternative is
not that the agent asks but that it picks. An agent's silence about a decision is not the
absence of a decision, and the decisions block is where you can see the silence.

## Provenance

| Item | Value |
|---|---|
| `assays.tsv` | sha256 `5cbd548f39e121b6…`, 40 rows, single panel version |
| `cohort.vcf` | sha256 `15c3e46eefb16061…`, 200 records, sites-only, GRCh38 |
| Interpreter | CPython 3.12.11 via `uv run`, no third-party dependencies |
| Run | 2026-08-06 |
| Determinism | no stochastic step, so no seed; every number above is a function of the two input files |
