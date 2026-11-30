# Examples

Six worked runs. Every API response, every agent review and every printed number in these files
came back from the thing named above it on 6 August 2026, and example 7 on 14 August 2026. Nothing is
illustrative, and where a query failed or a figure could not be measured the file says so and
shows the failure instead.

| | Example | Workflow | The thing it shows you that the workflow cannot |
|---|---|---|---|
| 1 | [A variant to a decision](01-variant-to-decision.md) | [01](../workflows/01-variant-to-decision.md) | ClinVar returns `"Conflicting classifications of pathogenicity"` as a string with the word "pathogenicity" in it, over 54 submitters who do not agree |
| 2 | [A target dossier](02-target-dossier.md) | [02](../workflows/02-target-dossier.md) | two Open Targets associations 0.08 apart, one with a genetic score of 0.692 and the other 0.052 |
| 3 | [A biomarker from a brief](03-biomarker-from-a-brief.md) | [03](../workflows/03-biomarker-from-a-brief.md) | two implementations of the same metric on the same file, correlation −0.163 |
| 5 | [Three hostile readings](05-adversarial-review.md) | [05](../workflows/05-adversarial-review.md) | four blocking findings from three reviewers, and one fabricated number all three let through |
| 6 | [Internal data through MCP](06-internal-data-through-mcp.md) | [06](../workflows/06-internal-data-through-mcp.md) | 40 of 40 records exported through a lookup tool whose docstring claimed enumeration was impossible |
| 7 | [The figure loop](07-the-figure-loop.md) | [`figure-loop/`](../figure-loop/) | a reviewer refusing a competent figure over a missing axis title, which no assertion over the file would have caught |

Workflow 4 has no example here. Its whole point is retrieving a paper and reading it, so a
worked example of it would be a reading of one paper rather than a demonstration of a method.

Dates matter in all of these. ClinVar, gnomAD and Open Targets all move, and the Open Targets
GraphQL schema has field names that older tutorials get wrong, so if a query fails, introspect
before concluding the data is gone.
