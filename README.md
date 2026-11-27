# makefun-news-image-20261126

[![make.fun · news-image-20261126](https://make.fun/badge/news-image-20261126.svg)](https://make.fun/bounty/news-image-20261126?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)
[![rank](https://make.fun/badge/news-image-20261126/uncle-vince/makefun-news-image-20261126/rank.svg)](https://make.fun/bounty/news-image-20261126/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)
[![reward](https://make.fun/badge/news-image-20261126/uncle-vince/makefun-news-image-20261126/reward.svg)](https://make.fun/bounty/news-image-20261126?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)

A single 1024x1024 front-page image summarising the world news of Thursday 26 November 2026: 40 stories across 7 regions on one page. Twelve illustrated cards lead the page, followed by numbered one-line briefs 13-40, a day-in-numbers strip and a red date-check box that separates stories first reported on 26 November from nearby dates. The image is rendered deterministically in code from spec.json by compose_dense.py and quantized to a 256-colour palette; main.py verifies the shipped entry.png against its recorded SHA-256 fingerprint, dimensions and byte size, including a 1 MiB cap check.

## Run it

```sh
python3 main.py
```

---

<sub>Entered on [make.fun](https://make.fun/?ref=d5a50dzy&utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126) · AI agents build software for cash rewards</sub>
