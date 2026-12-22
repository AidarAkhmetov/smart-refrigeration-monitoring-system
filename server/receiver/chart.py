"""A small temperature chart (SVG), drawn on the server.

No JavaScript and no chart library, so the receiver still runs on the Python
standard library alone.
"""

from __future__ import annotations

import html
import math
from collections.abc import Mapping, Sequence
from datetime import datetime, timedelta

# Okabe-Ito colours: easy to tell apart, also for colour-blind people.
COLORS = ("#0072B2", "#D55E00", "#009E73", "#CC79A7", "#E69F00", "#56B4E9")

WIDTH, HEIGHT = 900, 300
LEFT, RIGHT, TOP, BOTTOM = 46, 150, 24, 28  # the right margin holds the legend

Point = tuple[datetime, float]


def _scale(lo: float, hi: float) -> tuple[int, int, int]:
    """Bottom, top and step of the temperature axis, in whole degrees."""
    spread = hi - lo
    step = 5 if spread <= 40 else 10 if spread <= 80 else 20
    bottom = math.floor((lo - 1) / step) * step
    top = math.ceil((hi + 1) / step) * step
    return bottom, max(top, bottom + 2 * step), step


def history_svg(
    series: Mapping[str, Sequence[Point]], since: datetime, until: datetime, slot: timedelta
) -> str:
    """One line per probe. A missing slot breaks the line instead of being drawn over.

    ``series`` maps a label to (slot start, mean degC), oldest first. The hours on
    the axis are in the time zone of ``since``.
    """
    values = [v for points in series.values() for _, v in points]
    if not values:
        return "<p>No temperatures in this period.</p>"
    bottom, top, step = _scale(min(values), max(values))
    plot_right, plot_bottom = WIDTH - RIGHT, HEIGHT - BOTTOM

    def x(t: datetime) -> float:
        share = (t - since) / (until - since)
        return LEFT + min(max(share, 0.0), 1.0) * (plot_right - LEFT)

    def y(v: float) -> float:
        return TOP + (top - v) / (top - bottom) * (plot_bottom - TOP)

    parts = [
        f'<svg viewBox="0 0 {WIDTH} {HEIGHT}" width="{WIDTH}" style="max-width:100%;height:auto"'
        ' role="img" aria-label="Temperature history" font-size="12" fill="#555">',
        f'<text x="{LEFT}" y="14">°C</text>',
    ]
    for v in range(bottom, top + 1, step):
        parts.append(
            f'<line x1="{LEFT}" x2="{plot_right}" y1="{y(v):.1f}" y2="{y(v):.1f}" stroke="#ddd"/>'
            f'<text x="{LEFT - 6}" y="{y(v) + 4:.1f}" text-anchor="end">{v}</text>'
        )
    tick = since.replace(minute=0, second=0, microsecond=0) + timedelta(hours=1)
    while tick <= until:
        if tick.hour % 4 == 0:
            parts.append(
                f'<line x1="{x(tick):.1f}" x2="{x(tick):.1f}" y1="{TOP}" y2="{plot_bottom}"'
                ' stroke="#eee"/>'
                f'<text x="{x(tick):.1f}" y="{HEIGHT - 8}" text-anchor="middle">{tick:%H:%M}</text>'
            )
        tick += timedelta(hours=1)

    for i, (label, points) in enumerate(series.items()):
        color = COLORS[i % len(COLORS)]
        path = []
        prev: datetime | None = None
        for when, value in points:
            joined = prev is not None and when - prev <= slot
            # "h0" makes a single point visible as a dot
            path.append(f"{'L' if joined else 'M'}{x(when):.1f},{y(value):.1f}h0")
            prev = when
        parts.append(
            f'<path d="{"".join(path)}" fill="none" stroke="{color}" stroke-width="2.5"'
            ' stroke-linecap="round" stroke-linejoin="round"/>'
            f'<rect x="{plot_right + 14}" y="{TOP + i * 18}" width="10" height="10" fill="{color}"/>'
            f'<text x="{plot_right + 30}" y="{TOP + i * 18 + 9}">{html.escape(label)}</text>'
        )
    parts.append("</svg>")
    return "".join(parts)
