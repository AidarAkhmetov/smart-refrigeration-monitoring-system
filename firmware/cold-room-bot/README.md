# Cold room bot

The ESP32 reads the DS18B20 probe and talks to Telegram by itself over HTTPS. No computer has to run in the shop. This is "option A" from the [decisions](../../docs/decisions.md): quick to set up, but it has one known gap (see the end).

## What it does

| | |
|---|---|
| `/status` | Temperature now, the limits, Wi-Fi network and signal, time since the last restart |
| `/history` | Lowest and highest temperature of the last 24 h, and the average of every hour for the last 12 h |
| `/ok` or the 🔕 button | Silences the current alarm |
| `/on` | Turns the reminders for the current alarm back on |
| `/id` | Board name and firmware version |
| On its own | "Board switched on" after every power-up, with the reason (power on, hang, power dip...), so I can see when the power was gone |
| On its own | 🔴 too warm / 🔵 too cold / ⚠️ probe not answering, once the problem has lasted 30 s |
| On its own | ⏰ reminder every 15 s until somebody silences the alarm |
| On its own | ✅ back to normal |

The bot only answers one Telegram chat (mine). Anyone else who finds it gets no answer. Before the chat is set, it only tells a new chat its own chat id, nothing about the room.

A new alarm (or "back to normal" followed by a new problem) always starts the reminders again, even if the last one was silenced. Every state change has to last 30 s, so one bad reading doesn't send anything. "Back to normal" also needs 1 °C of margin inside the limit, so a temperature sitting right at the limit doesn't flip back and forth.

## History

The board keeps one point every 5 minutes (lowest, highest and average of the good reads in those 5 minutes), 288 points = 24 hours. It is only in the board's memory: it survives a Wi-Fi outage, but starts again empty after a restart. 5-minute slots without a good read are kept as gaps, and `/history` says how many minutes are missing. The board has no clock, so the hours are counted back from now ("2-3 h ago").

## Staying alive

- **Two Wi-Fi networks.** `secrets.h` can hold a second network (`WIFI_SSID_2`). The board takes whichever of the two it finds, so the same firmware works at home and in the shop.
- **Watchdog.** If the program hangs for 2 minutes, the board restarts itself and says so in the chat ("сработал сторожевой таймер").
- **Lost probe.** If the probe stops answering, the bot sends ⚠️ after 30 s, and the board keeps looking for it, so plugging it back in is enough.

## Limits

The limits in the code are for the desk test: **10 to 28 °C**. I test them with my hand and warm water. The cold room limits are not decided. First I need the setpoint and the defrost settings from the ETC-974, otherwise every defrost would raise an alarm.

## Wiring

Since December 7 the probe is wired as in the DS18B20 datasheet:

| Probe wire | Goes to |
|---|---|
| Red (power) | 3V3 |
| Black (ground) | GND |
| Yellow (data) | GPIO26 |
| 4.7 kOhm resistor | between the data line and 3V3 |

On the breadboard only one hole is free next to each pin, so 3V3 goes to the "+" rail with a jumper, and GPIO26 goes with a jumper to a free row above the board, where the yellow wire and the resistor sit. Note that the long breadboard's power rails are split in the middle: everything on the "+" rail has to be in the same half.

Before that, from November 26, the probe hung on three neighbouring pins (red at GPIO25, yellow at GPIO26, black at GPIO27). The board powered it from two pins, and the data line only had the ESP32's own weak pull-up, about 45 kOhm. With the probe in hot water about half of the reads came back as `-127` ("probe not answering"). With the proper wiring I saw no failed reads in my test, also in hot water. `PROBE_GPIO_POWER` in the code is now `false`; `true` is only for that old wiring.

## Setup

1. Copy `secrets.example.h` to `secrets.h` and fill in Wi-Fi and the bot token from @BotFather. Leave `ALLOWED_CHAT_ID` at 0.
2. Upload, write anything to the bot. It answers with your chat id. Put it into `secrets.h` and upload again.
3. Board: **ESP32 Dev Module**, upload speed **115200**. Libraries: OneWire, DallasTemperature, ArduinoJson 7.

`secrets.h` is in `.gitignore`. The token never goes into the code, the log or this repository. The serial log never prints the request address, because it contains the token.

## HTTPS

The board checks Telegram's certificate. [`telegram_ca.h`](telegram_ca.h) has the two GoDaddy root certificates the Telegram chain ended in on 2026-11-26 (valid until 2037). If Telegram changes its certificate provider, the board will log a connection error and this file has to be updated.

## Optional: status page

If `RECEIVER_URL` is set, the board also sends the same schema v1 message as the [heartbeat](../heartbeat/README.md) to the [server](../../server/README.md) on my laptop every 10 s, so the page shows the temperature too.

## "The board went silent" alarm (optional)

If the power or the internet goes out in the shop, the board can't tell anyone. Something outside the shop has to notice that the board stopped talking. Without a server of my own, a free "dead man's switch" service can do this, for example [healthchecks.io](https://healthchecks.io):

1. Create a check with a period of 5 minutes and a grace time of 5 minutes, and connect Telegram as the notification channel.
2. Put the check's ping URL (`https://hc-ping.com/...`) into `HEARTBEAT_URL` in `secrets.h` and upload.

The board pings that URL every minute, but only while the probe gives good reads. If the pings stop (no power, no internet, board hung, probe lost) the service sends the message. The ping URL is a secret too: it stays in `secrets.h`. [`heartbeat_ca.h`](heartbeat_ca.h) has the root certificates of hc-ping.com as seen on 2026-12-07.

Not set up yet: it needs an account, and I have not decided on it. The other way is my own server on a rented VPS, planned for later.

## Serial monitor

For checks on the desk: type `s` in the serial monitor (115200) for the status text and `h` for the history, the same text the bot would send.
