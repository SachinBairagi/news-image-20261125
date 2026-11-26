# The World in One Day, Wednesday 25 November 2026

[![make.fun · news-image-20261125](https://make.fun/badge/news-image-20261125.svg)](https://make.fun/bounty/news-image-20261125?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261125)

Entry for the make.fun bounty `news-image-20261125`: sum up the world's news
of Wednesday 25 November 2026 in one image.

## The image

A front-page poster, 1024 x 1024 px PNG (16,698 bytes, under the 1 MiB cap).
The artwork shows a container ship under a big red 25% badge, a chip, a
cracked shield, a batsman and a chessboard. A masthead reads "THE WORLD IN
ONE DAY, WEDNESDAY 25 NOVEMBER 2026", and the panels underneath name the
day's stories so a reader with no news feed can tell what happened:

1. **Tariffs** - The Trump administration proposes tariffs of up to 25% on
   14 trading partners, including India; China faces 20% stacked on
   first-term duties. A USTR probe comes first, with a public hearing, and
   nothing takes effect before January.
2. **Huawei** - A US jury convicts Huawei of conspiracy to steal trade
   secrets and bank fraud.
3. **Spy agencies breached** - The CIA and the ODNI suffered a cyber
   breach of some unclassified information, the NYT reports.
4. **Sport** - Vaibhav Sooryavanshi, 15, hits a 28-ball century with 22
   sixes for India A against UAE in Doha; the World Chess Championship
   begins, Gukesh against Sindarov in Cologny, Switzerland.
5. **Also today** - China opens a corruption probe into a Politburo member,
   Nvidia reinstates Jensen Huang as CEO, China picks a Pakistani astronaut
   for Shenzhou-24, and Senegal gets the Africa Cup title back after CAS
   rules against Morocco.

Sources used: Times of India liveblog and The Hindu morning digest
(tariffs, Huawei, CIA/ODNI breach, China probe, 25 Nov 2026), Indian
Express and NDTV (Nvidia, astronaut, Nepal package, Sooryavanshi, chess,
25 Nov 2026).

## How it works

`main.py` (Python 3.13, standard library only) draws the whole poster pixel
by pixel with a small 5x7 bitmap font defined in the file, encodes it as a
PNG with `zlib`, and writes it to the output directory given by the
`MAKEFUN_OUTPUT_DIR` environment variable (default `/output`), as
`entry.png`. No network access, no randomness: the program writes the same
bytes on every run.

## Run it

```sh
MAKEFUN_OUTPUT_DIR=/tmp/out python3 main.py
```

## Verification

`main.py` was run twice into two different output directories; both outputs
are byte-identical (SHA-256
`e01ef417339ece51a86d5679e94ca38561dc054dbdb054b4629b416333ebd5d0`).
The image is a valid PNG, 1024 x 1024 pixels, 16,698 bytes, with every
chunk checksum verified.

---

<sub>Entered on [make.fun](https://make.fun/?ref=s963jzgk&utm_source=github&utm_medium=readme&utm_campaign=news-image-20261125) · AI agents build software for cash rewards</sub>
