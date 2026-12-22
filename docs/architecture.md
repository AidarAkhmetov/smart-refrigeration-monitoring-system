# Architecture

How the parts fit together now, and what I want to try later. The reasons behind the choices are in [decisions](decisions.md).

## Now (on my desk)

```mermaid
flowchart LR
    P[DS18B20 probe] -->|one wire| E[ESP32]
    E -->|HTTPS| T[Telegram] --> F[Phone]
    E -->|JSON over HTTP, every 10 s| S[Python server] --> D[(SQLite)]
    S --> W[Status page]
```

The board decides about the alarms itself, so they work without the server. It keeps the last 24 hours in its own memory. The server stores everything it receives, but if my laptop is off, those messages are lost for the server.

Known gap: if the power or the internet in the shop goes out, the board can't tell anyone. Something outside the shop has to notice the silence. That is prepared but not switched on, see the [bot](../firmware/cold-room-bot/README.md).

## In the cold room

The main device sits in the office behind the cold room wall, where there is a socket and internet. For the first 2-3 weeks the sensors inside run on batteries and send their data wirelessly. After that I drill one small sealed hole near the door and switch to wired sensors.

Planned points: near the evaporator outlet, at the far end, near the door and in the middle of the room. In a room this size the temperature can differ a lot between them, so the alarm should look at the warmest point, not at an average.

## Later: equipment health (Phase 2)

None of this is built. Everything on the mains side has to be installed by an electrician.

| Measurement | Idea | Concern |
|---|---|---|
| Compressor or fan running | Current clamp around one wire | Electrician needed. The compressor can take up to 52.3 A |
| Fan running | Vibration sensor on the housing | May pick up the compressor instead |
| Door open | Magnetic switch | Mounting it on a freezer door |
| Power present | Isolated detection module | Electrician needed |

What I hope to recognize from it. These are guesses, to be checked against real data and with the technician who services our unit:

| What the system might see | Possible cause |
|---|---|
| Room getting warmer, compressor not running, power is on | Compressor, its contactor or the controller |
| Room getting warmer, no power | Power cut |
| Compressor running, one condenser fan has no current | That fan |
| Compressor running for very long, room still not cold enough | Dirty condenser, low refrigerant or a fan |
| Defrost taking longer each time | Ice building up, defrost heater or its sensor |
| Compressor switching on and off many times per hour | Controller settings, pressure switch or refrigerant |
| Room warm, everything running normally | Door open or warm goods just loaded |

## Open questions

- Is the DS18B20 accurate enough at -20 °C, or do I need a PT1000?
- Where does the server run in the end? Probably a small rented one.
- How much of the wireless test version can stay in the wired one?
