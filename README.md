[![make.fun](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/c/news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/ZLC829/make-fun-news-image-20261205/rank.svg)](https://make.fun/c/news-image-20261205)
[![reward](https://make.fun/badge/news-image-20261205/ZLC829/make-fun-news-image-20261205/reward.svg)](https://make.fun/c/news-image-20261205)

# The World in One Day — Saturday 5 December 2026

A one-image newspaper front page summing up the world news of
5 December 2026, built for the make.fun `news-image-20261205` contest.

- `entry.png` — the finished front page, 1024×1024 PNG.
- `main.py` — the entry program (Python standard library only, no
  network). It copies `entry.png` to `$MAKEFUN_OUTPUT_DIR/entry.png`,
  or `/output/entry.png` when the variable is unset.
- `render.py` — the local build tool that draws the page, including
  all thirteen flat vector-style illustrations, from code with Pillow.
- `NEWS.md` — the story log: every item, its source, its status label
  and the date-check exclusions.

The page carries 27 stories across six continents: three headline
cards, ten illustrated cards and fourteen AND ALSO briefs, plus a UTC
timeline, an IN NUMBERS strip, a world map with story pins and a
DATE CHECK box. News was checked to about 05:00 UTC on 5 December
2026; the inclusion rule is the contest's own — events that happened,
or were first reported, on 5 December 2026 in any time zone. Each card
is labelled TODAY, REPORTED, ONGOING, CLAIM or SCHEDULED, with the
real event day in its text where that differs.

Run it:

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

Rebuild the image (needs Pillow and the Liberation fonts):

```sh
python3 render.py
```
