---
name: figure-standards
description: Use when producing any plot or figure — exploratory, for a slide, for a report, or for publication.
---

# Making a figure that survives review

## The caption states the finding, not the contents

"Survival by treatment arm" describes axes. "Median OS 14.2 months versus 9.8, HR 0.62" states
what the reader should take away. Write the caption first; if you cannot, the figure has no
finding in it yet.

## Show the data, not only the summary

Bar charts of means hide everything. For n below about fifty, plot the points. Above that, plot
the distribution, as a box, violin or density, with the n stated on the panel. A mean quoted
without its spread is not a result.

## Every axis is labelled with a unit

Including the ones that seem obvious. "TMB" is not a label; "TMB (mutations/Mb, coding
footprint)" is, and it also forces the denominator question from `biomarker-analysis` to have
been answered.

## Colour carries meaning or it goes

If colour encodes nothing that position does not already encode, remove it. Where it does
encode something, use a palette that survives greyscale printing and deuteranopia — viridis for
continuous, Okabe-Ito for categorical. Never red-green for a contrast that matters.

## Do not truncate a value axis on a bar chart

A truncated axis exaggerates the difference, and a reviewer will say so. Truncate a line chart
axis if you must, and mark the break.

## Statistics on the panel or not at all

If a comparison is annotated, name the test, the n per group and the exact p rather than
asterisks, because `p = 0.043, Welch t, n = 12/14` is checkable and `*` is not.

## Output conventions

- Vector for anything going into a document: PDF or SVG
- 300 dpi minimum for raster, and only where raster is unavoidable
- Font size at final printed scale, not at the size it looks right on screen — nothing below
  7 pt when placed
- Filename carries the analysis and the date, so the figure can be traced back to the run

## Stop conditions

Do not plot a comparison the design cannot support. Two groups of three are a pilot, and the
figure should say pilot rather than imply a result.
