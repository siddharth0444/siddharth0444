# Scripts

The animated images in the profile README are drawn by these scripts, not by hand. Both use only the Python standard library.

| Script | Draws |
| :-- | :-- |
| `build_banner.py` | `assets/banner.svg`: scattered dots that settle into a real least-squares fit |
| `build_timeline.py` | `assets/experience-dark.svg` and `assets/experience-light.svg`: the experience timeline |

Run them from the repository root after changing the text or the data inside them:

```bash
python3 scripts/build_banner.py
python3 scripts/build_timeline.py
```

The output is the same every run, so `git diff` shows only what you changed. CI fails if the committed images don't match what the scripts draw.
