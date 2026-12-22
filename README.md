# Cold room monitor for our family fish shop

An ESP32 with a temperature probe that watches our shop's cold room and writes to my phone on Telegram when something goes wrong.

![Status page with the temperature chart](docs/images/status-page.png)

*The status page on my laptop, with the data I recorded on November 26. The peak is the probe in hot water.*

## Why

My parents run a small fish shop, and all our goods are kept in one cold room. A ready-made monitoring system costs around 500-800 euros, which is too much for us, so my dad drives to the shop every weekend just to check that it's cold.

In November 2026 my parents were away for a week and I had to check the cold room. I went every day, and on the last Sunday I decided to skip it because everything had been fine all week. That was the day it broke down. We found out the next evening and had to throw away about 2000 euros of goods.

It was my fault. I want to make sure it doesn't happen again, and that my parents don't have to spend their weekends driving to look at a thermometer.

## How it works

```mermaid
flowchart LR
    P[DS18B20 probe] --> E[ESP32]
    E -->|HTTPS| T[Telegram bot] --> F[Phone]
    E -->|Wi-Fi| S[Python server on my laptop] --> W[Status page with chart]
```

- **Alarms.** If it stays too warm or too cold for 30 seconds, or the probe stops answering, the bot writes to me and repeats it every 15 seconds until I press "silence".
- **Questions.** `/status` gives the temperature now, `/history` the last 24 hours.
- **No computer needed.** The bot runs on the board itself. The server is only for keeping the data and drawing the chart.
- **It looks after itself.** The board reconnects when Wi-Fi comes back, finds the probe again after it was unplugged, and restarts if it hangs.

## Where it stands

| | |
|---|---|
| ✅ | Cold room surveyed, firmware works and is tested on my desk |
| 🔄 | Probe accuracy test, settings of the cold room's controller, Wi-Fi inside the room |
| ⬜ | 2-3 weeks of testing in the cold room, then the final installation |

Nothing is installed in the cold room yet, and the alarm limits are still test values. All stages: [roadmap](docs/roadmap.md).

## The cold room

![The condensing unit behind the shop](docs/evidence/outdoor-unit.jpg)

One freezer room of 106 m², kept at -18 to -20 °C, with one condensing unit, one evaporator and an Elitech ETC-974 controller. Every nameplate is in the [site survey](docs/site-survey.md).

My device only watches. It is never connected to the refrigeration unit's wiring or to mains voltage, so if it breaks, the cold room keeps working as before.

## What's where

| | |
|---|---|
| [firmware/cold-room-bot](firmware/cold-room-bot/README.md) | The program on the ESP32 |
| [server](server/README.md) | The Python server and its tests |
| [hardware](hardware/bench-prototype.md) | Parts list and wiring |
| [tools](tools/README.md) | Scripts for the probe accuracy test |
| [docs/project-log.md](docs/project-log.md) | What I did each day. **Start here** |
| [docs/decisions.md](docs/decisions.md) | Bigger choices and why I made them |
| [docs/requirements.md](docs/requirements.md) | What the system has to do |
| [docs/architecture.md](docs/architecture.md) | How the parts fit together, ideas for later |
| [docs/testing-plan.md](docs/testing-plan.md) | What gets tested before it goes into the cold room |

## Author

Aidar Akhmetov
