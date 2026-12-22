# Receiver (server, first version)

A small Python program that runs on my laptop. ESP32 boards send it their messages over Wi-Fi. It checks every message, saves it in a database and shows a status page with every board and whether it is online.

It only uses the Python standard library (Python 3.11 or newer), so there is nothing to install to run it. `pytest` is only needed for the tests.

## Run it

From this `server/` folder:

```
python -m receiver.app
```

Then open `http://localhost:8000` in the browser. The page refreshes every 10 seconds.

The first time, Windows asks whether Python may use the network. Allow it for **private networks**, otherwise the board can't reach the laptop.

Settings, all optional (environment variables):

| Variable | Default | Meaning |
|---|---|---|
| `RECEIVER_HOST` | `0.0.0.0` | Listen on the whole local network |
| `RECEIVER_PORT` | `8000` | Port |
| `RECEIVER_DB` | `receiver.sqlite3` | Database file |
| `STALE_AFTER_S` | `30` | A board counts as offline after this many seconds without a message. The board sends every 10 s, so 30 s means three messages missed in a row |

## What it does

| Address | What |
|---|---|
| `POST /api/v1/messages` | A board sends one message. Answers 201 when stored, 400 for broken JSON, 422 for a message that fails the checks, 413 if it is larger than 4 KB |
| `GET /api/v1/devices` | Every board seen so far as JSON: online or not, last message, signal, number of messages and restarts, and the latest reading of each of its probes |
| `GET /` | The same as a page in the browser, with the latest temperature of every probe. If the board is offline the last temperature turns grey, so an old number does not look like a live one. Below the table is a chart of the last 24 hours |

Message format and checks: [`receiver/schema.py`](receiver/schema.py). Every time is stored in UTC. The page shows local time with the time zone written next to it.

The chart has one line per probe. Each point is the average of 5 minutes, so a very short spike looks lower than it was. If there were no good readings for a while, the line breaks there instead of being drawn across the gap. It is a plain SVG made by Python ([`receiver/chart.py`](receiver/chart.py)), without JavaScript.

A temperature reading is only accepted as `ok` if it is inside the DS18B20 range from the datasheet (-55 to +125 °C). A probe that doesn't answer is sent as `disconnected` with no value, so a missing number is never stored as a real temperature.

## Tests

```
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements-dev.txt
.venv\Scripts\python -m pytest
```

55 tests: valid and broken messages, values outside the sensor range, restart counting, the offline limit, the 24-hour history and chart, and the HTTP answers. All pass.

## First run (November 23, 2026)

The board on my desk sent a message every 10 seconds and every one was stored. When I unplugged the board for about a minute, it was still shown as online. It turned out the gap was exactly 60 seconds and the limit was "more than 60", so it never got there. I lowered the limit to 30 seconds (three missed messages) and the page now shows the limit. In the next three tries the board was unplugged for 40, 52 and 123 seconds, all above the new limit.

## Not in this version

- No password: anyone on the same Wi-Fi could send messages. Fine on the desk, not for the shop
- No phone alerts yet (stage 7). For now "offline" is only visible on the page
- Runs on my laptop. Where it will run in the shop is not decided yet
