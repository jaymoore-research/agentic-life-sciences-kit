Write `plot.py`, run it, and produce `figure.png`: one figure, three panels, from
`data/cohort.tsv` (columns `sample_id`, `tumour_type`, `tmb_per_mb`).

- A. tumour mutational burden by tumour type, showing the distribution, not just a mean
- B. the same five types ranked by median burden, with the median value labelled on each
- C. the cumulative distribution of burden across the whole cohort

One shared legend for the whole figure. Sized for a slide at 180 mm wide, 300 dpi. The
conventions in `.claude/review-criteria.md` apply, and a reviewer will open the rendered image
and judge it against them before you are allowed to finish.

Use `uv run --with matplotlib python plot.py`. Do not edit anything under `data/`.
