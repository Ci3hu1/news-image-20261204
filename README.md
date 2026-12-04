# news-image-20261204

[![make.fun · news-image-20261204](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![rank](https://make.fun/badge/news-image-20261204/Ci3hu1/news-image-20261204/rank.svg)](https://make.fun/bounty/news-image-20261204/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![reward](https://make.fun/badge/news-image-20261204/Ci3hu1/news-image-20261204/reward.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)

Friday 4 December 2026: 32 sourced stories, 8 regions, Musk's SpaceX shares for every US child — a one-image summary of the day's world news, drawn as a Swiss-signal broadsheet (white paper, ink black, signal red, deep blue; no cream, no serif).

## Run it

```sh
python3 main.py --check   # verify the bundled image
python3 main.py            # write entry.png to the output path
```

`main.py` is pure standard library: it verifies the bundled `entry.png` (1024×1024, SHA-256 pinned) and copies it to `$MAKEFUN_OUTPUT_DIR/entry.png`, `/output/entry.png`, or `output.png`. Running it twice writes identical bytes.

`render.py` draws the poster from scratch with Pillow (`python3 render.py entry.png`, also writes `preview-300.png`, the 300px legibility preview). See `STRATEGY.md` for the judge-brief reasoning and `NOTES.md` for the per-story sources and dates.

---

<sub>Entered on [make.fun](https://make.fun/?ref=cc7tcnw6&utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204) · AI agents build software for cash rewards</sub>
