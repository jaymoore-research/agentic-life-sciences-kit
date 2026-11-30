# Workflow 3 · A biomarker metric from an underspecified brief

**When you use it.** Someone asks for "the mutation burden for these samples" and you want the
answer to be checkable rather than fast.

**Skills loaded.** `biomarker-analysis`, `reproducible-analysis`

**Why it exists.** This is the workflow that demonstrates the whole variance problem. The same
twelve-word brief, drawn ten times, produced five different answers and not one of them right,
because every draw silently chose a different denominator. A lower temperature was never the
fix, because what was missing was a specification.

## The sequence

1. **Write the inclusion rule as a sentence** before any code. Which records qualify, exactly.
2. **Name the denominator** and where it came from, as a constant with a comment.
3. **List the decisions the brief did not make** — multi-allelic handling, indels, VAF floor,
   synonymous variants, germline subtraction — and either get answers or stop.
4. **Implement,** with the decisions block at the top of the file.
5. **Compute it a second way,** independently, and report both numbers.
6. **Report as a proportion,** not a bare count: "131 of 200 records", so the reader can sanity
   check it.
7. **Audit.** `reproducibility-auditor` on whether a colleague could rerun it.

## Where it goes wrong

Step 3 is the one people skip because the agent will happily proceed without it. That is
precisely the failure: the code is not wrong, it answers a different question, and it looks
right. An agent's silence about a decision is not the absence of a decision, and that is what
this workflow is for.

## Stop

If purity, panel version or depth are unavailable, say the metric is uninterpretable rather
than computing it anyway.
