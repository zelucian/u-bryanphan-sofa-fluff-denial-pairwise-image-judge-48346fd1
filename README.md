# Sofa Fluff Denial: Pairwise Image Judge

[![make.fun bounty](https://make.fun/badge/u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1.svg)](https://make.fun/bounty/u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1)
[![rank](https://make.fun/badge/u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1/zelucian/u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1/rank.svg)](https://make.fun/bounty/u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1)
[![reward](https://make.fun/badge/u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1/zelucian/u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1/reward.svg)](https://make.fun/bounty/u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-sofa-fluff-denial-pairwise-image-judge-48346fd1)

A golden retriever sits statue-proud on the rug in front of a teal sofa
whose right cushion has plainly exploded. Stuffing drifts through the
air, piles up on the floor, balances on his nose, sticks to his paw and
tail, and sits on his head like a wig - with a guilty tuft still at the
corner of his mouth. He, meanwhile, wears a tilted halo, raised brows
and an innocent side-eye aimed firmly away from the wreck. A crooked
picture frame and a torn fabric flap complete the evidence he is
pretending not to see.

The picture is drawn procedurally in flat editorial-cartoon poster
shapes with Python 3 and Pillow only: the scene is rendered at 2x in a
1024x1024 design space and downscaled with Lanczos for clean edges.
No text, one clear comic idea, readable at thumbnail size.

## Run

```sh
python3 main.py
```

This writes `/output/entry.png` (creating `/output` if needed) and
`entry-preview.png` beside `main.py`, both 1024x1024 PNG.
