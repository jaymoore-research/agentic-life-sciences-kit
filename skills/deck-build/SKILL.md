---
name: deck-build
description: Use when generating or editing a PowerPoint deck programmatically — building slides from a markdown outline, inserting figures, reordering or renumbering sections, adding speaker notes, or checking that a generated .pptx actually renders without overflowing text.
---

# Building a deck you have not looked at yet

Generating a `.pptx` is easy and generating a *correct* one is not, because nothing in the
file format stops you writing text that overflows its box, a figure that sits on top of a
bullet, or a slide that is blank. python-pptx accepts all three without complaint. Each rule
below cost a rebuild on a real deck.

## Render the deck and look at it before you say it is done

The rest of this skill depends on this one. A `.pptx` that was never rendered has not been
checked, and the failure modes are all visual: text past the bottom of the slide, a caption
underneath a figure that is underneath another figure, a slide that is technically present and
practically empty.

Convert and rasterise:

```bash
soffice --headless --convert-to pdf deck.pptx
pdftoppm -jpeg -r 150 deck.pdf slide
```

Then measure rather than eyeball. The cheap automatic check is the ink extent, meaning the
bounding box of everything non-white on the page:

```python
from PIL import Image, ImageChops

def ink_bbox(path):
    """The box containing every non-white pixel, or None if the slide is blank."""
    im = Image.open(path).convert("RGB")
    white = Image.new("RGB", im.size, (255, 255, 255))
    return ImageChops.difference(im, white).getbbox()
```

Three assertions catch most of it. A `None` bbox is a blank slide. A bbox whose bottom sits
within a few pixels of the image height is text running off the slide. A bbox shorter than
about a fifth of the slide height is a thin slide that has probably lost its body. Report the
slide numbers that fail rather than a pass or fail for the deck.

Look at the images as well, for anything a bounding box cannot see. A figure overlapping a
bullet has a perfectly reasonable ink extent.

## Size a figure from the content above it, never from a constant

The specific bug: a figure was placed at a fixed top offset that assumed a one-line caption,
so every slide with a two-line caption had the figure sitting on the second line.

Derive the geometry instead. Set the body height from the number of bullets, then start the
figure below wherever the body actually ended:

```python
caption_height = 0.34 * len(bullets) + 0.1     # inches, at this deck's body size
body.height = Inches(caption_height)
top = 2.1 + caption_height + 0.25              # a quarter inch of air under the text
box_w, box_h = 11.9, 7.15 - top
```

Those constants belong to one template's geometry and are worth re-deriving rather than
copying: measure your own title block and margins once, then compute from them. The principle
transfers even where the numbers do not, which is that nothing below a variable-height element
may have a fixed position.

Set width and height explicitly on every picture. A figure added with only a width keeps its
own aspect ratio, which is usually what you want, but a figure added with neither is inserted
at its native pixel size and hangs off the slide.

## Reorder slides by moving XML elements, and do it last

python-pptx has no public API for moving a slide, so reordering means editing the slide id
list directly:

```python
lst = prs.slides._sldIdLst
wanted = {by_title[t] for t in sequence}
moving = {int(e.get("id")): e for e in list(lst) if int(e.get("id")) in wanted}
```

Two things about this bite. It reaches into a private attribute, so pin your python-pptx
version if the build has to be reproducible. And any pass that depends on slide position —
numbering, "continued" markers, section dividers, a contents slide — must run **after** the
reorder rather than before, or it numbers the old sequence. Ordering those passes wrongly
produces a deck in which every number is plausible and wrong, which is worse than one that is
obviously broken.

## Add speaker notes by cloning a placeholder that exists

`slide.notes_slide` creates a notes slide on demand, but the placeholder you want may not be
on it. Check for the notes text frame and clone the layout's placeholder when it is missing
rather than assuming `notes_text_frame` is there. On a deck built from a stripped template it
often is not, and the failure is an `AttributeError` deep inside a loop that has already
written forty slides.

Keep the notes to what the presenter does and says. Notes are the natural home for everything
that must not go on screen: the click order, the number to expect, and the answer to the
question somebody always asks.

## State the claim on the slide and keep the evidence with the figure

A slide that asserts a number should be traceable to where the number came from, so carry the
source with the figure — the script that generated it, the query, the date — in the notes or
in a per-figure index beside the images. A deck that cannot answer "where did 131 come from"
three months later is a deck that gets quietly distrusted.

If a figure cannot be sourced, do not draw it. A plausible chart with no measurement behind it
is the most expensive kind of slide, because it survives review.

## Output conventions

Report the deck as a slide count and a list of failures rather than as a narrative: `97 slides,
0 blank, 0 overflowing, 2 thin (slides 41, 88)`. Name figures by the slide they belong to,
`NN-slug.png` where `NN` is the slide number, so a file matches a slide without opening either.

State prices and token counts as measured or estimated and say which. Where a cost is quoted
without caching, write "uncached" beside it.

## Stop conditions

Stop and ask rather than guess when:

- The template's geometry is unknown and you are about to hard-code offsets. Measure it or ask
  for the template.
- A figure's underlying number cannot be traced to a script, a query or a citation.
- The rendering toolchain is unavailable. Without `soffice` you cannot check the deck, and a
  deck you cannot check is a draft, so say so rather than reporting it as finished.
- The outline implies more slides than the brief asked for. Slide count is the author's call.

## The pptx skill that ships with Claude Code

Anthropic publishes a `pptx` skill covering similar ground, and it is the better tool when you
are working inside Claude Code, so use it there:

    https://github.com/anthropics/skills/blob/main/skills/pptx/SKILL.md

It is deliberately **not** vendored into this repository and must not be. Its licence prohibits
retaining copies outside Anthropic's services, creating derivative works and distributing to
third parties, while this kit is Apache 2.0 and is handed to third parties. Reference it, do
not copy it.

Everything above is written from this kit's own deck tooling and carries the repository's
licence.
