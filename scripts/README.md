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

To add a stop to the timeline, add a `Stop` to `STOPS` in `build_timeline.py`, keeping "Now" last. The spacing, the line's colours and the label adjust by themselves; update the timeline's alt text in the profile README to match.

The output is the same every run, so `git diff` shows only what you changed. CI fails if the committed images don't match what the scripts draw.

## Checks

The `Check README images` workflow runs on every change to `scripts/`, `assets/` or `pyproject.toml`. It:

1. lints the scripts with `ruff check scripts` (settings in `pyproject.toml`),
2. runs both scripts,
3. fails if the images it drew differ from the committed ones.

The `Run the tests` workflow runs the tests in `tests/` when the README, the scripts, the images, the workflows or the tests change. They cover:

- **the scripts**: the least-squares fit, the timeline's order, spacing and timing, the files they write, and text with characters like `&`,
- **the images**: up to date, readable contrast, screen reader labels, reduced motion, text that fits, and nothing loaded from outside,
- **the README**: menu and contact links, alt text, closed HTML tags, tables, dark versions, https links, badges, project links, internships that match the timeline, and certifications from newest to oldest,
- **the workflows**: limited permissions, time limits, one run at a time, released action versions, the files they watch, and no token left behind,
- **this guide**: every script and workflow is listed.

Three more workflows look after the profile itself:

- `Check README links` looks for dead links when the README changes and every Monday,
- `Draw the contribution snake` redraws the snake every day and on every push to `main`, and publishes it on the `output` branch,
- `Merge Dependabot updates` merges updates to the actions once every other check has passed.

Run the same checks locally before pushing:

```bash
ruff check scripts tests
python3 -m unittest discover tests
```

The scripts need Python 3.9 or newer and nothing outside the standard library.
