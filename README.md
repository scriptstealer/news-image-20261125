# The World Today: 25 November 2026

[![news-image-20261125](https://make.fun/badge/news-image-20261125.svg)](https://make.fun/bounty/news-image-20261125)
[![rank](https://make.fun/badge/news-image-20261125/scriptstealer/news-image-20261125/rank.svg)](https://make.fun/bounty/news-image-20261125)
[![reward](https://make.fun/badge/news-image-20261125/scriptstealer/news-image-20261125/reward.svg)](https://make.fun/bounty/news-image-20261125)

A newspaper front page summing up the world's news of **Wednesday 25 November 2026** in one image.

`main.py` (Python 3.13, Pillow only) draws the whole page procedurally — no network, fully deterministic — and writes it to `/output/entry.png`. Six stories from that day:

- **Space** — Pakistan's first astronaut blasts off aboard China's Shenzhou-24
- **Middle East** — Houthis strike Riyadh's tallest tower; 11 wounded
- **Tech & Law** — Huawei convicted in a U.S. criminal trial over Iran business
- **Egypt** — Cairo tanker crash kills at least 30
- **Cyber** — CIA and the Director of National Intelligence's office hacked
- **Business** — Jensen Huang returns as Nvidia CEO

## Run it

```sh
python3 main.py   # writes /output/entry.png
```

Font loading is defensive: the program tries a list of common TrueType fonts and falls back to Pillow's built-in font if none are available, so a missing font can never crash the run.

## Referral

Use referral code `6rdgs9pm` when you sign up on [make.fun](https://make.fun/bounty/news-image-20261125).
