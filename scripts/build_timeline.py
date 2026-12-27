"""Build the animated Experience timeline (dark and light) used in the README.

Run: python3 scripts/build_timeline.py
"""

from html import escape
from pathlib import Path
from typing import NamedTuple

ASSETS = Path(__file__).resolve().parent.parent / "assets"


class Stop(NamedTuple):
    year: str
    title: str
    detail: str
    color: str


# One entry per stop, left to right. The last stop is drawn as "now",
# with a hollow centre and a steady pulse.
STOPS = [
    Stop("2023", "Web Development", "Intern · Upflairs", "#F472B6"),
    Stop("2024", "Data Science", "Intern · Upflairs", "#38BDF8"),
    Stop("2026", "Data Science", "Intern · Cognifyz", "#34D399"),
    Stop("Now", "Open to work", "Data Science · ML", "#FBBF24"),
]

THEMES = {
    "dark": {"text": "#E6EDF3", "muted": "#9198A1", "line": "#30363D", "page": "#0D1117"},
    "light": {"text": "#1F2328", "muted": "#59636E", "line": "#D1D9E0", "page": "#FFFFFF"},
}

WIDTH, HEIGHT, LINE_Y = 840, 170, 62
LOOP = 7  # seconds for the light to travel the line once
TRAVEL = 0.7  # share of the loop the light spends crossing; it rests for the remainder


def build(name: str) -> str:
    if len(STOPS) < 2:
        raise ValueError("the timeline needs at least two stops to draw a line between")
    if name not in THEMES:
        raise ValueError(f"unknown theme {name!r}, expected one of: {', '.join(THEMES)}")
    theme = THEMES[name]
    label = escape(f"Experience timeline, {STOPS[0].year} to {STOPS[-1].year.lower()}")
    step = WIDTH // len(STOPS)  # space between stops
    first, last = step // 2, WIDTH - step // 2
    stops = []
    for i, (year, title, detail, color) in enumerate(STOPS):
        x = first + i * step
        # Each stop pulses as the light reaches it
        delay = LOOP * TRAVEL * i / (len(STOPS) - 1)
        now = i == len(STOPS) - 1
        core = theme["page"] if now else color
        stops.append(f"""
  <g text-anchor="middle">
    <circle class="{'beat' if now else 'ring'}" cx="{x}" cy="{LINE_Y}" r="9" fill="none" stroke="{color}" stroke-width="2" style="animation-delay:{0 if now else delay:.2f}s"/>
    <circle cx="{x}" cy="{LINE_Y}" r="9" fill="{core}" stroke="{color}" stroke-width="3"/>
    <text x="{x}" y="32" font-size="17" font-weight="700" fill="{color if name == 'dark' else theme['text']}">{escape(year)}</text>
    <text x="{x}" y="108" font-size="19" font-weight="600" fill="{theme['text']}">{escape(title)}</text>
    <text x="{x}" y="133" font-size="16" fill="{theme['muted']}">{escape(detail)}</text>
  </g>""")

    gradient = "".join(
        f'<stop offset="{i / (len(STOPS) - 1):.3f}" stop-color="{stop.color}"/>' for i, stop in enumerate(STOPS)
    )
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {HEIGHT}" width="{WIDTH}" height="{HEIGHT}" role="img" aria-label="{label}" font-family="-apple-system, 'Segoe UI', Helvetica, Arial, sans-serif">
  <title>{label}</title>
  <defs><linearGradient id="path" gradientUnits="userSpaceOnUse" x1="{first}" y1="0" x2="{last}" y2="0">{gradient}</linearGradient></defs>
  <style>
    .ring, .beat {{ opacity: 0; transform-box: fill-box; transform-origin: center; }}
    .ring {{ animation: ring {LOOP}s ease-out infinite; }}
    .beat {{ animation: beat 2s ease-out infinite; }}
    .light {{ opacity: 0; animation: travel {LOOP}s linear infinite; }}
    @keyframes ring {{ 0% {{ opacity: .9; transform: scale(1); }} 18%, 100% {{ opacity: 0; transform: scale(2.6); }} }}
    @keyframes beat {{ 0% {{ opacity: .9; transform: scale(1); }} 80%, 100% {{ opacity: 0; transform: scale(2.4); }} }}
    @keyframes travel {{ 0% {{ opacity: 1; transform: translateX(0); }} {TRAVEL - 0.01:.0%} {{ opacity: 1; }} {TRAVEL:.0%}, 100% {{ opacity: 0; transform: translateX({last - first}px); }} }}
    @media (prefers-reduced-motion: reduce) {{ .ring, .beat, .light {{ animation: none; }} }}
  </style>
  <path d="M{first} {LINE_Y}H{last}" stroke="{theme['line']}" stroke-width="4" stroke-linecap="round"/>
  <path d="M{first} {LINE_Y}H{last}" stroke="url(#path)" stroke-width="4" stroke-linecap="round" opacity=".55"/>
  <circle class="light" cx="{first}" cy="{LINE_Y}" r="5" fill="{theme['text']}"/>{''.join(stops)}
</svg>
"""


def main() -> None:
    ASSETS.mkdir(exist_ok=True)
    for name in THEMES:
        out = ASSETS / f"experience-{name}.svg"
        out.write_text(build(name), encoding="utf-8")
        print(f"wrote {out.relative_to(ASSETS.parent)}")


if __name__ == "__main__":
    main()
