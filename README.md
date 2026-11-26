[![make.fun](https://make.fun/badge/news-image-20261125.svg)](https://make.fun/bounty/news-image-20261125)
[![rank](https://make.fun/badge/news-image-20261125/akbare12/news-25-b103-numbers/rank.svg)](https://make.fun/bounty/news-image-20261125)
[![reward](https://make.fun/badge/news-image-20261125/akbare12/news-25-b103-numbers/reward.svg)](https://make.fun/bounty/news-image-20261125)

# The World in Numbers — 25 November 2026

One-page newspaper image (1024x1024) summing up world news on
Wednesday 25 November 2026: **50 stories across 10 regions** —
3 heroes, 10 cards, 37 more in the ALSO column.

## The numbers angle

A strip of the 6 biggest numbers of the day leads the page:
Kospi **-6.16%**, China tariff **20%**, **76** hostages freed in
Cartagena, **31** killed in the Cairo tanker fire, **9,500** lbs of
lead azide blown up in Iowa, and the **$740M** Australia–Solomon
Islands pact. Every hero and every card carries its own big-number
badge, set fully inside its scene.

## Hero trio

1. **Trump hits 14 partners with new tariffs** — China 20%, EU 15%.
2. **Kospi crashes 6.16%** — Samsung -9.87%, SK Hynix -11.05%.
3. **First foreign astronaut boards Tiangong** — Shenzhou-24 launches
   08:18 Beijing time with Pakistan's Muhammad Zeeshan Ali aboard.

Each hero carries a one-line WHY IT MATTERS. The Bogor gold mine
(9 dead, 17 trapped) is a card. A two-line DATE CHECK keeps
24 November stories out of the 25 November record, and every story
carries a certainty letter — **C** confirmed, **R** reported,
**CL** claim — explained in the HOW SURE legend. A numbered world map
(pins 1–13), a 6-milestone UTC timeline, and a region bar totalling
50 complete the page.

## How it runs

- `gen.py` (Pillow, build time only) renders `entry.png`.
- `main.py` is standard-library only: it copies `entry.png` into
  `MAKEFUN_OUTPUT_DIR` (default `out/`).

```sh
python3 gen.py            # renders entry.png
python3 main.py           # copies entry.png to out/entry.png
```

## Sources

Reuters, AP, BBC, CNN, Xinhua, Korea Exchange, pm.gov.au.
All stories dated 25 November 2026; items marked R were reported
that day.
