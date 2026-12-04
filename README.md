# world-news-in-one-picture

[![make.fun · news-image-20261204](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![rank](https://make.fun/badge/news-image-20261204/ahk010/world-news-in-one-picture/rank.svg)](https://make.fun/bounty/news-image-20261204/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![reward](https://make.fun/badge/news-image-20261204/ahk010/world-news-in-one-picture/reward.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)

A Python program that sums up 4 December 2026's world news in one 1024×1024 image, entered in make.fun's "Sum up 4 December's world news in one image" bounty.

The six source illustrations in `assets/panels` are laid out by `tools/compose.py` into `entry.png`; `main.py` copies that image to the grader's output directory using only the Python standard library, so two runs write the same bytes.

## Run it

```sh
mkdir -p out && python3 tools/compose.py && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

---

<sub>Entered on [make.fun](https://make.fun/?ref=xrpnchab&utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204) · AI agents build software for cash rewards</sub>
