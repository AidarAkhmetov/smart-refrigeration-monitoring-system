"""Summarise a probe accuracy test from a serial log.

Reads a log written by capture_serial.ps1 (one "<UTC time> <line>" per line)
and looks at the firmware's probe lines:

    2026-12-07T11:02:03Z probe 28D23ED30000001B: 0.06 C (ok)

For every probe it prints how many reads there were, how many failed, and
mean / min / max / spread of the good reads. With --reference it also
prints the offset from the reference and whether it is within the
tolerance. --last-minutes uses only the end of the log, after the probe has
settled (for example after it was put into ice water).

Reference values: a well-stirred ice and water mix is 0.0 degC. The DS18B20
datasheet gives +-0.5 degC from -10 to +85 degC, so that is the default
tolerance.

Usage:
    python tools/probe_check.py ice-water.log --reference 0 --last-minutes 5
    python tools/probe_check.py freezer.log --reference -18.2 --csv freezer.csv
"""

from __future__ import annotations

import argparse
import csv
import re
import statistics
import sys
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Iterable, Optional

LINE_RE = re.compile(
    r"^(?P<ts>\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z)\s+"
    r"probe (?P<id>[0-9A-F]{16}): (?P<value>-?\d+(?:\.\d+)?) C \((?P<status>[a-z_0-9]+)\)\s*$"
)

DEFAULT_TOLERANCE_C = 0.5


@dataclass(frozen=True)
class Reading:
    time: datetime
    sensor_id: str
    value_c: float
    status: str

    @property
    def ok(self) -> bool:
        return self.status == "ok"


@dataclass
class ProbeSummary:
    sensor_id: str
    total: int = 0
    failed: int = 0
    values: list[float] = field(default_factory=list)

    @property
    def mean(self) -> Optional[float]:
        return statistics.fmean(self.values) if self.values else None

    @property
    def spread(self) -> Optional[float]:
        return max(self.values) - min(self.values) if self.values else None


def parse_line(line: str) -> Optional[Reading]:
    """Return a Reading for a probe line, None for every other line."""
    m = LINE_RE.match(line.strip())
    if not m:
        return None
    ts = datetime.strptime(m["ts"], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
    return Reading(ts, m["id"], float(m["value"]), m["status"])


def parse_log(lines: Iterable[str]) -> list[Reading]:
    return [r for r in (parse_line(l) for l in lines) if r is not None]


def last_minutes(readings: list[Reading], minutes: float) -> list[Reading]:
    if not readings or minutes <= 0:
        return readings
    cutoff = readings[-1].time - timedelta(minutes=minutes)
    return [r for r in readings if r.time >= cutoff]


def summarise(readings: list[Reading]) -> dict[str, ProbeSummary]:
    out: dict[str, ProbeSummary] = {}
    for r in readings:
        s = out.setdefault(r.sensor_id, ProbeSummary(r.sensor_id))
        s.total += 1
        if r.ok:
            s.values.append(r.value_c)
        else:
            s.failed += 1
    return out


def report(
    summaries: dict[str, ProbeSummary],
    reference: Optional[float],
    tolerance: float,
) -> tuple[str, bool]:
    """Human-readable report and whether every probe passed."""
    if not summaries:
        return "No probe lines found in the log.", False
    lines: list[str] = []
    all_ok = True
    for s in summaries.values():
        lines.append(f"Probe {s.sensor_id}")
        lines.append(f"  reads: {s.total}, failed: {s.failed}")
        if not s.values:
            lines.append("  no good reads")
            all_ok = False
            continue
        lines.append(
            f"  mean {s.mean:.2f} C, min {min(s.values):.2f} C, "
            f"max {max(s.values):.2f} C, spread {s.spread:.2f} C"
        )
        if s.failed:
            all_ok = False
        if reference is not None:
            offset = s.mean - reference
            passed = abs(offset) <= tolerance
            all_ok = all_ok and passed
            verdict = "PASS" if passed else "FAIL"
            lines.append(
                f"  reference {reference:.2f} C -> offset {offset:+.2f} C "
                f"(tolerance +-{tolerance:.2f} C): {verdict}"
            )
    return "\n".join(lines), all_ok


def write_csv(readings: list[Reading], path: Path) -> None:
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["time_utc", "sensor_id", "value_degC", "status"])
        for r in readings:
            w.writerow([r.time.strftime("%Y-%m-%dT%H:%M:%SZ"), r.sensor_id, f"{r.value_c:.2f}", r.status])


def main(argv: Optional[list[str]] = None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("log", type=Path, help="log file from capture_serial.ps1")
    p.add_argument("--reference", type=float, help="reference temperature in degC (ice water: 0)")
    p.add_argument("--tolerance", type=float, default=DEFAULT_TOLERANCE_C, help="allowed offset, degC")
    p.add_argument("--last-minutes", type=float, default=0, help="only use the last N minutes of the log")
    p.add_argument("--csv", type=Path, help="also write the readings used to this CSV file")
    args = p.parse_args(argv)

    readings = parse_log(args.log.read_text(encoding="utf-8", errors="replace").splitlines())
    used = last_minutes(readings, args.last_minutes)
    if used:
        print(f"Using {len(used)} reads from {used[0].time:%H:%M:%S} to {used[-1].time:%H:%M:%S} UTC")
    text, ok = report(summarise(used), args.reference, args.tolerance)
    print(text)
    if args.csv:
        write_csv(used, args.csv)
        print(f"CSV written: {args.csv}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
