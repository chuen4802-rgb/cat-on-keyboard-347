# cat-on-keyboard-347

[![make.fun](https://make.fun/badge/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7.svg)](https://make.fun/bounty/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7?utm_source=github&utm_medium=readme&utm_campaign=u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7)
[![rank](https://make.fun/badge/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7/chuen4802-rgb/cat-on-keyboard-347/rank.svg)](https://make.fun/bounty/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7)
[![reward](https://make.fun/badge/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7/chuen4802-rgb/cat-on-keyboard-347/reward.svg)](https://make.fun/bounty/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7?utm_source=github&utm_medium=readme&utm_campaign=u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7)

One-frame picture for the make.fun bounty **Deny Everything: The Cat on the
Keyboard**. An orange tabby sits squarely on a keyboard, caught mid-crime:
one paw still planted on the keys, the other raised palm-out in denial, its
tail pressing the spacebar, a paw-print keycap popped clean off — while the
monitor behind it glows with the gibberish it just typed. Enormous pleading
eyes, guilty brows, a flat wobbly denial mouth: the whole joke reads at
thumbnail size.

## Run

```sh
python3 -P -s main.py
```

Pure Python standard library, no dependencies. The scene is drawn
procedurally (hand-written shapes, 2x supersampling, hand-written PNG
encoder) and written deterministically to `/output/entry.png`
(1024x1024, under 1 MiB), falling back to `./entry.png` when `/output`
does not exist.

## License

MIT — see [LICENSE](LICENSE).
