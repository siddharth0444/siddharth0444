"""Build the animated README banner: scattered dots settle into a real least-squares fit.

Run: python3 scripts/build_banner.py
"""

import random
from html import escape
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "assets" / "banner.svg"

NAME = "Siddharth Rajak"
FIELDS = ["Data Science", "Machine Learning"]

WIDTH, HEIGHT = 840, 190
LEFT, RIGHT, TOP, BOTTOM = 470, 800, 34, 150  # plot area
COLORS = ["#38BDF8", "#F472B6", "#34D399", "#FBBF24", "#A78BFA"]
COUNT = 34
SEED = 4  # fixed so every run draws the same banner


def sample(rng: random.Random) -> list[tuple[float, float]]:
    """Noisy points around an upward trend, with x and y from 0 to 1."""
    xs = [(i + 0.2 + rng.random() * 0.6) / COUNT for i in range(COUNT)]
    return [(x, 0.5 + 0.7 * (x - 0.5) + 0.2 * (rng.random() + rng.random() - 1)) for x in xs]


def fit(points: list[tuple[float, float]]) -> tuple[float, float, float]:
    """Ordinary least squares: intercept, slope and R squared."""
    if len({x for x, _ in points}) < 2 or len({y for _, y in points}) < 2:
        raise ValueError("a fit needs points with at least two different x and two different y values")
    mx = sum(x for x, _ in points) / len(points)
    my = sum(y for _, y in points) / len(points)
    sxx = sum((x - mx) ** 2 for x, _ in points)
    sxy = sum((x - mx) * (y - my) for x, y in points)
    syy = sum((y - my) ** 2 for _, y in points)
    slope = sxy / sxx
    return my - slope * mx, slope, sxy**2 / (sxx * syy)


def px(x: float) -> float:
    return LEFT + x * (RIGHT - LEFT)


def py(y: float) -> float:
    return BOTTOM - y * (BOTTOM - TOP)


def build() -> str:
    rng = random.Random(SEED)
    points = sample(rng)
    intercept, slope, r2 = fit(points)

    dots = []
    for i, (x, y) in enumerate(points):
        # Each dot starts somewhere random in the banner and flies to its place
        dx, dy = rng.uniform(0, WIDTH) - px(x), rng.uniform(0, HEIGHT) - py(y)
        dots.append(
            f'<circle class="dot" cx="{px(x):.1f}" cy="{py(y):.1f}" r="4" fill="{COLORS[i % len(COLORS)]}" '
            f'style="--x:{dx:.0f}px;--y:{dy:.0f}px;animation-delay:{0.3 + rng.random() * 0.4:.2f}s"/>'
        )

    label = escape(f"{NAME}, {' and '.join(FIELDS)}")
    line = f"M{px(0):.1f} {py(intercept):.1f}L{px(1):.1f} {py(intercept + slope):.1f}"
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {HEIGHT}" width="{WIDTH}" height="{HEIGHT}" role="img" aria-label="{label}" font-family="-apple-system, 'Segoe UI', Helvetica, Arial, sans-serif">
  <title>{label}</title>
  <defs><linearGradient id="bg"><stop offset="0" stop-color="#0D1117"/><stop offset=".55" stop-color="#111827"/><stop offset="1" stop-color="#1E1B4B"/></linearGradient></defs>
  <style>
    .dot {{ animation: settle 1.8s cubic-bezier(.2, .8, .2, 1) backwards; }}
    .line {{ stroke-dasharray: 1; animation: draw 1s ease-out 2.2s backwards; }}
    .r2 {{ animation: show .6s ease-out 3s backwards; }}
    @keyframes settle {{ from {{ opacity: .25; transform: translate(var(--x), var(--y)); }} }}
    @keyframes draw {{ from {{ stroke-dashoffset: 1; }} to {{ stroke-dashoffset: 0; }} }}
    @keyframes show {{ from {{ opacity: 0; }} }}
    @media (prefers-reduced-motion: reduce) {{ .dot, .line, .r2 {{ animation: none; }} }}
  </style>
  <rect width="{WIDTH}" height="{HEIGHT}" rx="12" fill="url(#bg)"/>
  {''.join(dots)}
  <path class="line" pathLength="1" d="{line}" fill="none" stroke="#E6EDF3" stroke-width="2.5"/>
  <text class="r2" x="{RIGHT}" y="172" text-anchor="end" font-size="14" font-family="ui-monospace, Menlo, Consolas, monospace" fill="#94A3B8">R² = {r2:.2f}</text>
  <text x="40" y="98" font-size="46" font-weight="700" fill="#E6EDF3">{escape(NAME)}</text>
  <text x="42" y="132" font-size="19" fill="#94A3B8">{escape(' · '.join(FIELDS))}</text>
</svg>
"""


def main() -> None:
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(build(), encoding="utf-8")
    print(f"wrote {OUT.relative_to(OUT.parent.parent)}")


if __name__ == "__main__":
    main()
