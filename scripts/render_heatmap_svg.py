#!/usr/bin/env python3
"""Draw the public contribution calendar as a monochrome star chart."""

from __future__ import annotations

import argparse
import json
import os
from datetime import date, timedelta
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_INPUT = ROOT / "data" / "contributions.json"
DEFAULT_OUTPUT = ROOT / "assets" / "stars.svg"
PITCH = 15
STARS = (
    (1.4, "#444"),
    (2.2, "#888"),
    (2.8, "#aaa"),
    (3.5, "#ddd"),
    (4.2, "#fff"),
)


def build_svg(payload: dict[str, Any], static: bool = False) -> str:
    days = sorted(payload["days"], key=lambda item: item["date"])
    if not days:
        raise ValueError("No contribution days to render")

    first = date.fromisoformat(days[0]["date"])
    last = date.fromisoformat(days[-1]["date"])
    sunday = first - timedelta(days=(first.weekday() + 1) % 7)
    left = 450 - (last - sunday).days // 7 * PITCH / 2
    stats = payload["stats"]
    total = stats["total"]
    peak = max(day["count"] for day in days)
    parts = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 194" role="img" aria-labelledby="title desc">',
        f'<title id="title">{total:,} public contributions</title>',
        f'<desc id="desc">{first} to {last}. Each column is a week, starting on Sunday. Brighter stars indicate more contributions.</desc>',
        '<rect width="900" height="194" rx="13" fill="#0b0b0b"/>',
        '<g fill="#ddd" font-family="Consolas, monospace" font-size="14">',
        '<text x="46" y="39" letter-spacing="1.5">PUBLIC ACTIVITY</text>',
        f'<text x="854" y="39" text-anchor="end">{total:,} contributions  /  {stats["active_days"]} active days</text>',
        '</g>',
    ]
    if not static:
        parts.append('''<style>
          @media (prefers-reduced-motion: no-preference) {
            @keyframes twinkle { 50% { opacity: .45; } }
            .peak { animation: twinkle 4s ease-in-out infinite; }
          }
        </style>''')
    for day in days:
        week, weekday = divmod((date.fromisoformat(day["date"]) - sunday).days, 7)
        x = left + week * PITCH
        y = 74 + weekday * PITCH
        radius, color = STARS[day["level"]]
        count = day["count"]
        label = f'{day["date"]}: {count} contribution' + ('' if count == 1 else 's')
        if count == peak and peak > 0:
            parts.append(
                f'<path class="peak" transform="translate({x} {y})" fill="#fff" '
                'd="M0 -9 Q1 -1 9 0 Q1 1 0 9 Q-1 1 -9 0 Q-1 -1 0 -9Z">'
                f'<title>{label}</title></path>'
            )
        else:
            parts.append(
                f'<circle cx="{x}" cy="{y}" r="{radius}" fill="{color}">'
                f'<title>{label}</title></circle>'
            )
    parts.append('</svg>')
    return '\n'.join(parts) + '\n'


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, default=DEFAULT_INPUT)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--static", action="store_true")
    args = parser.parse_args()

    payload = json.loads(args.input.read_text(encoding="utf-8"))
    static = args.static or os.environ.get("STATIC") == "1"
    args.output.write_text(build_svg(payload, static=static), encoding="utf-8")
    print(f"Rendered {len(payload['days'])} contribution stars to {args.output}")


if __name__ == "__main__":
    main()
