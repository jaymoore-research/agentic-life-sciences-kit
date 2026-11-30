# Fixtures

`assays.tsv` is forty synthetic samples with a fixed seed. Nothing in here is real, nothing is
derived from anything real, and it exists so the MCP skeleton can be run and audited without
anybody pointing a server at a store that matters.

Columns: `sample_id`, `tumour_type`, `panel_version`, `variants_pass`, `tmb_per_mb`, `purity`,
`mean_depth`. The panel version carries its coding footprint, because that is the denominator
`skills/biomarker-analysis` refuses to let you leave implicit.

`cohort.vcf` is 200 synthetic sites-only records, also with a fixed seed, used by
[`examples/03`](../examples/03-biomarker-from-a-brief.md). It has eight columns, no `##FORMAT`
lines and no sample columns, which is the point: there is no route from it to a per-sample
burden, so anyone who divides its PASS count by a footprint has computed the mutation burden of
a file.

Checksums, so a run can be shown to have used these and not something else:

```
assays.tsv  sha256:5cbd548f39e121b6
cohort.vcf  sha256:15c3e46eefb16061
```
