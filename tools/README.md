# Tools

Small helpers for tests on the desk.

## Probe accuracy test

Two steps: record what the board prints, then let the script do the math.

```powershell
# 1. Record 20 minutes (close the Arduino serial monitor first)
powershell -ExecutionPolicy Bypass -File tools\capture_serial.ps1 -Port COM3 -Minutes 20 -Out ice-water.log

# 2. Summary of the last 5 minutes, compared with 0 °C
python tools\probe_check.py ice-water.log --reference 0 --last-minutes 5 --csv ice-water.csv
```

`capture_serial.ps1` writes every line the board prints with the UTC time in front. It needs nothing but Windows PowerShell.

`probe_check.py` (Python 3, no extra packages) prints for every probe: number of reads, failed reads, mean, min, max and spread. With `--reference` it adds the offset and PASS/FAIL against the tolerance, by default ±0.5 °C, the accuracy the DS18B20 datasheet gives from -10 to +85 °C. It also fails if any read failed. `--last-minutes` skips the start, while the probe is still cooling down.

How I do the ice water test:

1. A glass filled to the top with crushed ice, then cold water up to just below the ice. Stir and wait 2 minutes. This mix is 0.0 °C, as long as there is ice in all of it.
2. Start the recording, put the steel tip in the middle of the glass, not touching the bottom or the wall.
3. Stir now and then. After 20 minutes stop and run the script.

For the freezer the reference is a separate thermometer lying next to the probe. Its own accuracy limits the result, so I write both down.

Tests: `python -m pytest tools/tests`.
