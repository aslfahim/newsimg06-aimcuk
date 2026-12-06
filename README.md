# Sunday 6 December 2026 — The World in Postcards

[![make.fun](https://img.shields.io/badge/make.fun-news--image--20261206-blue)](https://make.fun/c/news-image-20261206)

**Bounty:** [Sum up 6 December's world news in one image](https://make.fun/c/news-image-20261206)

The day's news as stamped postcards from 6 continents pinned on a wall:
**44 numbered postcards**, each with a place stamp, a short headline and the
date — under the masthead **SUNDAY 6 DECEMBER 2026**, with the three lead
stories up front (F-16 down near Hormuz, Gambia votes with marbles, Hadjar's
maiden F1 pole), an airmail border, a "6 DEC 2026" postmark, a region key and
a date-check line. 6 continents: North America 6, South America 2, Europe 8,
Africa 5, Asia 20, Oceania 3.

## Files

- `gen_image.py` — PIL renderer; draws the image and writes `entry.png`
  (1024x1024, under 1 MiB).
- `main.py` — stdlib-only entry point; verifies the PNG (magic bytes,
  dimensions, size) and copies it to `$MAKEFUN_OUTPUT_DIR/entry.png`.
- `entry.png` — the rendered image.

## Run

```sh
python3 gen_image.py
MAKEFUN_OUTPUT_DIR=out python3 main.py
```

## License

MIT — see [LICENSE](LICENSE).
