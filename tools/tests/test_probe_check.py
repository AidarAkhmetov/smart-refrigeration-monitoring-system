import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import probe_check as pc  # noqa: E402

ID = "28D23ED30000001B"


def line(sec: int, value: str, status: str = "ok", sid: str = ID) -> str:
    return f"2026-12-07T11:{sec // 60:02d}:{sec % 60:02d}Z probe {sid}: {value} C ({status})"


def test_parse_line_ok():
    r = pc.parse_line(line(5, "0.06"))
    assert r is not None
    assert r.sensor_id == ID
    assert r.value_c == pytest.approx(0.06)
    assert r.ok
    assert r.time.second == 5


def test_parse_line_negative_and_failed():
    r = pc.parse_line(line(0, "-127.00", "disconnected"))
    assert r is not None and r.value_c == -127.0 and not r.ok


@pytest.mark.parametrize(
    "text",
    [
        "2026-12-07T11:00:00Z Wi-Fi: Aidar, -52 dBm",
        "probe 28D23ED30000001B: 0.06 C (ok)",          # no timestamp
        "2026-12-07T11:00:00Z probe XYZ: 0.06 C (ok)",  # bad id
        "",
    ],
)
def test_other_lines_are_ignored(text):
    assert pc.parse_line(text) is None


def test_summary_counts_failed_reads_separately():
    rs = pc.parse_log([line(0, "0.10"), line(10, "-127.00", "disconnected"), line(20, "-0.10")])
    s = pc.summarise(rs)[ID]
    assert s.total == 3 and s.failed == 1
    assert s.mean == pytest.approx(0.0)
    assert s.spread == pytest.approx(0.2)


def test_last_minutes_keeps_only_the_settled_end():
    rs = pc.parse_log([line(0, "17.0"), line(240, "0.5"), line(400, "0.1"), line(600, "0.0")])
    used = pc.last_minutes(rs, 5)
    assert [r.value_c for r in used] == [0.1, 0.0]  # 600 s - 5 min = from 300 s on


def test_report_pass_within_tolerance():
    s = pc.summarise(pc.parse_log([line(0, "0.20"), line(10, "0.30")]))
    text, ok = pc.report(s, reference=0.0, tolerance=0.5)
    assert ok and "PASS" in text and "+0.25" in text


def test_report_fail_outside_tolerance():
    s = pc.summarise(pc.parse_log([line(0, "0.70"), line(10, "0.80")]))
    text, ok = pc.report(s, reference=0.0, tolerance=0.5)
    assert not ok and "FAIL" in text


def test_report_fails_when_reads_failed_even_if_accurate():
    s = pc.summarise(pc.parse_log([line(0, "0.00"), line(10, "-127.00", "disconnected")]))
    _, ok = pc.report(s, reference=0.0, tolerance=0.5)
    assert not ok


def test_report_without_probe_lines():
    text, ok = pc.report({}, reference=0.0, tolerance=0.5)
    assert not ok and "No probe lines" in text


def test_two_probes_are_reported_separately():
    other = "28AAAAAAAAAAAAAA"
    s = pc.summarise(pc.parse_log([line(0, "0.1"), line(0, "0.3", sid=other)]))
    assert set(s) == {ID, other}


def test_main_end_to_end(tmp_path, capsys):
    log = tmp_path / "ice.log"
    log.write_text("\n".join([line(0, "17.00"), line(400, "0.12"), line(410, "0.06")]), encoding="utf-8")
    out_csv = tmp_path / "ice.csv"
    code = pc.main([str(log), "--reference", "0", "--last-minutes", "1", "--csv", str(out_csv)])
    assert code == 0
    assert "PASS" in capsys.readouterr().out
    rows = out_csv.read_text(encoding="utf-8").splitlines()
    assert rows[0] == "time_utc,sensor_id,value_degC,status" and len(rows) == 3
