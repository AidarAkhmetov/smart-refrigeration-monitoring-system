# Testing plan

What I check before trusting the system with the real cold room.

## 1. Probe accuracy (desk) ⬜

- Ice water (0 °C), then a home freezer (around -18 °C) next to a reference thermometer. How I do it: [tools](../tools/README.md).
- Write down the offset of each probe and decide if it needs a correction.

Pass: within the accuracy from requirement R-04 after correction.

## 2. Probe faults (desk) 🔄

- ✅ Unplug the probe while the device is running (December 2026: warning came, back to normal after plugging it in).
- ⬜ Short the data line.

Pass: the bot reports the fault and the board doesn't restart in a loop.

## 3. Network and power (desk) 🔄

- ✅ Router off for 3 minutes (December 2026: the board came back online by itself, without a restart).
- ⬜ Router off for an hour.
- ⬜ Unplug the device and measure how long the "device offline" alarm takes. This needs the alarm to be switched on first.

Pass: the board always comes back on its own, and the offline alarm arrives within the time from the requirements.

## 4. Server (automated) 🔄

- ✅ Good messages are stored; broken ones and impossible values are rejected; a silent board is shown as offline.
- ⬜ A repeated message is stored only once.

## 5. Alarms ✅ on the desk, ⬜ in the cold room

- ✅ Warm and hot water: the alarms came and repeated until silenced (November 26).
- ⬜ The same with the real limits for the cold room.

## 6. Test in the cold room ⬜

- Run next to the existing controller for 2-3 weeks and compare with its display.
- Count false alarms during defrost and fix them.

Pass: no real problem missed and almost no false alarms.
