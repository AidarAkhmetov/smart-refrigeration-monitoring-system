"""Tests for the 24 h temperature history and the chart."""

from __future__ import annotations

from collections.abc import Iterator
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

from receiver.app import render_chart
from receiver.chart import history_svg
from receiver.schema import Message, Reading
from receiver.storage import Storage

T0 = datetime(2026, 11, 26, 12, 0, tzinfo=timezone.utc)
SLOT = timedelta(minutes=5)
NODE, PROBE = "esp32-a8032a5d0424", "28D23ED30000001B"


@pytest.fixture
def storage(tmp_path: Path) -> Iterator[Storage]:
    s = Storage(tmp_path / "test.sqlite3")
    yield s
    s.close()


def save(
    storage: Storage, when: datetime, value: float | None, status: str = "ok", node: str = NODE
) -> None:
    reading = Reading(PROBE, "temperature", value, "degC", status)
    storage.save(Message(node, "test", 1, 10, -50, (reading,)), "ip", when)


def test_history_averages_each_slot(storage: Storage) -> None:
    save(storage, T0, 20.0)
    save(storage, T0 + timedelta(minutes=4), 22.0)
    save(storage, T0 + timedelta(minutes=5), 30.0)
    history = storage.history(T0, T0 + timedelta(hours=1), SLOT)
    assert history == {(NODE, PROBE): [(T0, 21.0), (T0 + SLOT, 30.0)]}


def test_history_skips_faults(storage: Storage) -> None:
    save(storage, T0, None, "disconnected")
    save(storage, T0, 85.0, "suspect_85")
    assert storage.history(T0, T0 + timedelta(hours=1), SLOT) == {}


def test_history_only_covers_the_period(storage: Storage) -> None:
    save(storage, T0 - timedelta(seconds=1), 1.0)
    save(storage, T0, 2.0)
    save(storage, T0 + timedelta(hours=1, seconds=1), 3.0)
    history = storage.history(T0, T0 + timedelta(hours=1), SLOT)
    assert history == {(NODE, PROBE): [(T0, 2.0)]}


def test_chart_breaks_the_line_at_a_gap() -> None:
    points = [(T0, 1.0), (T0 + SLOT, 2.0), (T0 + 3 * SLOT, 3.0)]
    svg = history_svg({"probe": points}, T0, T0 + timedelta(hours=1), SLOT)
    path = svg.split('<path d="')[1].split('"')[0]
    assert path.count("M") == 2
    assert path.count("L") == 1


@pytest.mark.parametrize("value", [-55.0, -18.5, 0.0, 125.0])
def test_chart_draws_a_single_point_inside_the_frame(value: float) -> None:
    svg = history_svg({"probe": [(T0, value)]}, T0, T0 + timedelta(hours=1), SLOT)
    y = float(svg.split('<path d="M')[1].split(",")[1].split("h0")[0])
    assert 24 <= y <= 272


def test_chart_without_data(storage: Storage) -> None:
    assert "No temperatures" in render_chart(storage, T0)


def test_chart_keeps_the_same_probe_on_two_nodes_apart(storage: Storage) -> None:
    save(storage, T0, 1.0)
    save(storage, T0, 2.0, node="esp32-000000000002")
    assert render_chart(storage, T0 + SLOT).count("<path") == 2


def test_chart_escapes_labels() -> None:
    svg = history_svg({"<b>": [(T0, 1.0)]}, T0, T0 + timedelta(hours=1), SLOT)
    assert "<b>" not in svg
