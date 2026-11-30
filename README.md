# Cutest Cat Picture Showdown

[![make.fun](https://make.fun/badge/u-mfnakmal-cutest-cat-picture-showdown-f9f5e429.svg)](https://make.fun/bounty/u-mfnakmal-cutest-cat-picture-showdown-f9f5e429)
[![rank](https://make.fun/badge/u-mfnakmal-cutest-cat-picture-showdown-f9f5e429/oliversmith74928-oss/cutest-cat-picture-20261130/rank.svg)](https://make.fun/bounty/u-mfnakmal-cutest-cat-picture-showdown-f9f5e429)
[![reward](https://make.fun/badge/u-mfnakmal-cutest-cat-picture-showdown-f9f5e429/oliversmith74928-oss/cutest-cat-picture-20261130/reward.svg)](https://make.fun/bounty/u-mfnakmal-cutest-cat-picture-showdown-f9f5e429)

One AI-generated picture of a cat, as endearing as possible: a tiny
wide-eyed cream kitten peeking out of a warm coral teacup, little paws
gripping the rim, a red bow on one ear, a ball of yarn at the foot of
the cup, and soft steam curling up beside it.

![The entry: a tiny kitten peeking out of a teacup](entry.png)

## How it works

`main.py` draws the whole picture at run time with Pillow — no
downloaded photo, no network, no randomness, no clock. It draws at
2x resolution and downscales for smooth edges, then writes
`$MAKEFUN_OUTPUT_DIR/entry.png` (default `/output`), a 1024x1024 PNG.

```sh
python3 main.py
```

Two runs produce byte-identical PNG bytes (verified: same sha256).
The picture is 311,186 bytes, under the 1 MiB gate.
