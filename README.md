[![make.fun · news-image-20261204](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![rank](https://make.fun/badge/news-image-20261204/sw897636-web/news-image-20261204/rank.svg)](https://make.fun/bounty/news-image-20261204/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![reward](https://make.fun/badge/news-image-20261204/sw897636-web/news-image-20261204/reward.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)

# The World in One Day — Friday, 4 December 2026

A make.fun entry for the `news-image-20261204` bounty: one image summing up
Friday 4 December 2026's world news.

## The image

1024×1024, rendered with Pillow (`render.py`, DejaVu fonts), newspaper style:
a navy masthead naming the day, then a 2×4 grid of the day's stories, each
with a date block, an icon, a bold headline and a one-line fact. Every fact
was verified against a published source on 4 December 2026:

| Cell | Story | Fact on the image |
| --- | --- | --- |
| FRI · Hong Kong | Abby Choi murder verdict | Ex-husband, father, brother guilty; life terms |
| FRI · Markets | Bitcoin two-year low | $51,575 as AI encryption fears bite |
| FRI · Australia | Woolworths hack | Up to 14m customers' data exposed |
| FRI · Saudi Arabia | Missile over Riyadh | Saudi defences intercept cruise missile |
| FRI · Australia | Sydney 41.7°C | Total fire ban as heat hits 41.7°C |
| FRI · Indonesia | Papua riots | Dozens killed; police put toll at 62 |
| THU NIGHT · Venezuela | González returns | Exiled opposition leader landed in Caracas |
| FRI · UK / US | US warns UK on BBC levy | Washington warns UK over streaming levy |

Footer: BTC $51,575 · Brent $92.10 (Fri morning). Sources: BBC · Reuters ·
RTHK · SCMP · Guardian · ABC · Al Jazeera · SMH · detikNews.

## Run

```sh
python3 render.py entry.png   # re-render the image (offline, deterministic)
mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts   # copies entry.png to out/entry.png
```

`main.ts` only copies the committed `entry.png` to the output directory, so
both runs write byte-identical output. No network access.

## License

MIT — see `LICENSE`.
