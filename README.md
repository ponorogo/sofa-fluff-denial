# Room Service: I Found This Fluff, Sir

[![make.fun · u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1](https://make.fun/badge/u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1.svg)](https://make.fun/bounty/u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1)
[![rank](https://make.fun/badge/u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1/ponorogo/sofa-fluff-denial/rank.svg)](https://make.fun/bounty/u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1)
[![reward](https://make.fun/badge/u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1/ponorogo/sofa-fluff-denial/reward.svg)](https://make.fun/bounty/u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1)

An entry for the [make.fun bounty "Sofa Fluff Denial: Pairwise Image Judge"](https://make.fun/bounty/u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1).

The staging: the golden retriever is not confessing — he is *staff*. Bow-tied
like a butler, he sits proudly in the middle of the exploded cushion's
wreckage and presents a silver tray of fluff, evidence tag attached, with a
side-eye grin and one line of dialogue: "I FOUND THIS, SIR." The torn cushion
shell, the burst stuffing, the paw-print trail through the drifts and the
single tuft stuck to his crown tell the rest of the story.

`main.py` is a pure-stdlib editorial-cartoon rasteriser: it draws the scene
from vector shapes on a 2x supersampled canvas, box-downsamples to
1024x1024, and writes the PNG with `zlib` + `struct`. No dependencies,
fully deterministic.

## Run

```sh
python3 main.py
# writes /output/entry.png (1024x1024)
ENTRY_OUT=/tmp/entry.png python3 main.py   # override the output path
```
