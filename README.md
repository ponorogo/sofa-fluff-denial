[![make.fun · u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1](https://make.fun/badge/u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1.svg)](https://make.fun/bounty/u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1)
[![make.fun rank · ponorogo/sofa-fluff-denial](https://make.fun/badge/u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1/ponorogo/sofa-fluff-denial/rank.svg)](https://make.fun/bounty/u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1)
[![make.fun reward · ponorogo/sofa-fluff-denial](https://make.fun/badge/u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1/ponorogo/sofa-fluff-denial/reward.svg)](https://make.fun/bounty/u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1)

# The Cat Did It — Exhibit A

**Case closed. Unfortunately for the defence, so is the evidence.**

The burgundy sofa has been exploded from the inside, and sitting in
the exact crater where the cushion used to be is a golden retriever
wearing the stuffing as a magnificent white wig — a cloud of fluff
piled high on his head, one last tuft still stuck to his nose. He is
not hiding. He is not even sorry. Paw crossed smugly over his belly,
side-eye locked on the jury, he holds up a hand-lettered wooden sign
he clearly prepared in advance:

> **THE CAT DID IT** ➜

The red arrow points at the accused: a small grey cat perched at the
far end of the wreckage under a glowing halo, wearing the flat,
half-lidded expression of a scapegoat who has sat through this exact
trial before. One tiny tuft of fluff clings by her ear — planted
evidence, or set dressing. She is not denying anything either. She
doesn't have to. The wig is doing all the talking.

## The defence vs. Exhibit A

| The defence claims | Exhibit A shows |
|---|---|
| "The cat did it" — sign, arrow, total confidence | A retriever in a wig made of the victim, fluff on his nose |
| An innocent bystander, merely present | The suspect enthroned in the middle of the shredded sofa, stuffing piled around him like snow |
| A dangerous feline culprit | A haloed cat, untouched and unimpressed, at the one clean end of the sofa |
| A spontaneous, honest accusation | A hand-painted sign. With an arrow. This denial was *premeditated* |

## Remaining evidence, itemised

- One (1) sofa, burgundy, formerly furniture, now a crime scene —
  fabric torn open, stuffing worn, piled, and strewn across the floor.
- Oversized paw prints across the floorboards, leading away from the
  wreckage. Not cat-sized.
- One framed portrait on the wall: dog and cat, back when they were
  friends. The betrayal has a history.
- One halo. Suspiciously convenient — and somehow the most believable
  thing in the room.

That is the whole joke, readable in one glance: the crime scene, the
false accusation, and the scapegoat's deadpan — three beats, no
caption needed. He didn't just deny destroying the sofa. He built a
case, painted the signage, and presented Exhibit A against himself.

**Verdict: the cat did not do it.**

## How it works

`main.py` is a single self-contained Python program (standard library
only). The 1024×1024 artwork is embedded as base64 JPEG data; running
the program decodes it and writes it out.

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 -P -s main.py
```

This writes `out/entry.png` (a 1024×1024 JPEG, under 1 MiB). Without
`MAKEFUN_OUTPUT_DIR`, the program writes to `/output/entry.png`.

## License

MIT — see [LICENSE](LICENSE).
