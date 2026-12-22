# Project log

Short notes on what I did and what I learned, newest at the top. The full details are in the other documents, and every change is in the Git history.

---

## December 23, 2026

- Tested bot 0.3 on my desk. `/status` and `/history` answer.
- Pulled the probe's data wire out for a minute: the bot sent the "probe problem" warning, and "back to normal" after I plugged it back in.
- Switched the router off for 3 minutes: the board got back online by itself, without a restart.
- Stage 5 (firmware) is done. Next: the ice water test, to see how accurate the probe is.
- Added a chart of the last 24 hours to the server's status page. I checked it with the data I recorded on November 26: the hot water test is easy to see, and the times without data show up as gaps.
- Tidied up the repository: shorter README, no more duplicate pages, and removed the two early test programs (`bench-test`, `heartbeat`) that the bot replaced. They are still in the Git history.

---

## December 7, 2026

- Wired the probe properly: red to 3V3, black to GND, yellow to GPIO26, and the 4.7 kOhm resistor between data and 3V3. The resistor bands are yellow-violet-black-brown-brown, which is 4.7 kOhm.
- Only one hole is free next to each pin, so I used the "+" rail for 3V3 and a jumper from GPIO26 to a free row above the board. I only had two jumpers, so the black wire went straight next to GND and its jumper was used for GPIO26.
- Found out the long power rails on my breadboard are cut in the middle. Two wires in the "+" rail only connect if they are in the same half.
- Result: the probe reads about 17.4 °C in my room with no failed reads, and also in hot water. Before, about half of the reads in hot water failed.
- Bot version 0.3: `/history` (min, max and hourly averages of the last 24 h), two Wi-Fi networks so the same board works at home and in the shop, a watchdog that restarts the board if it hangs, and the reason for every restart in the "switched on" message.
- Prepared an optional "board went silent" alarm through a free ping service. The board pings it every minute, and the service writes to Telegram when the pings stop. Not switched on yet.
- Wrote two small tools for the accuracy test: one records what the board prints, one computes mean, spread and the offset from 0 °C in ice water.

---

## November 26, 2026

- The probe and the 4.7 kOhm resistors arrived. The probe's ID starts with `28`, so it really is a DS18B20. First reading: 20.9 °C in my room.
- Building on the breadboard was harder than I thought. The board is so wide that only one hole is left next to each pin, and my wires kept landing one hole off, because the pins look shifted on a photo taken at an angle. I stopped guessing from photos and wrote a small test program that looks for the probe on the pins itself.
- The status page now shows the temperature next to "online/offline". If the board goes offline, the old temperature turns grey.
- Made a Telegram bot that runs on the ESP32 itself. It answers `/status`, warns when the temperature stays outside the limits for 30 s, and keeps reminding me every 15 s until I press "silence". Tested it with warm and hot water (49 °C and 70 °C): the alarms came.
- In hot water many readings failed. The probe hangs on the ESP32's weak built-in pull-up instead of the 4.7 kOhm resistor right now. Next step: the proper wiring from the datasheet.

---

## November 23, 2026

- The parts arrived two days early, except the temperature probes and the resistors.
- The laptop saw the board but there was no COM port. The USB chip is a CP2102 and Windows had no driver for it. I installed it from the Silicon Labs website.
- Uploaded my first programs. One just prints the chip data and scans Wi-Fi: our home network is at -49 dBm. The temperature program also runs and correctly says it found 0 sensors.
- One upload failed at the default speed. At 115200 it works every time.
- Found out the board is too wide for one breadboard and I only have male-male wires. I need female-male wires.
- Started the server early, before the probes arrive. The board now sends a short status message to my laptop every 10 seconds over Wi-Fi, and the laptop stores it and shows when the board goes offline. In the first version every board was called `esp32-000000000000`, because I read the MAC address before Wi-Fi was started. Fixed.

---

## November 21-22, 2026

- Went to the cold room and photographed every nameplate: condensing unit, compressor, condenser, evaporator, receiver, controller. Now the [site survey](site-survey.md) is based on nameplates instead of receipts.
- Found a mistake of mine: the ceiling is 3.0 m, not 3.5 m. I had misread the plan.
- Marked the evaporator, the door and the office on the building plan. The evaporator hangs on the far wall, about 12 m from the door.
- We got permission to drill one hole between the office and the cold room for the sensor cable. I only get one try, so I decided to test with battery sensors first for 2-3 weeks and drill only at the very end.
- Chose the parts for the first build on my desk: two ESP32 boards with external antennas and DS18B20 temperature sensors. Checked every shop page before ordering. One sensor was out of stock, one board needed an extra antenna, and one resistor listing was in the car parts section.
- Stage 1 (site survey) is done.
- Added the nameplate photos as [evidence](evidence/README.md) and drew a [sketch of the room](images/room-sketch.svg) with the planned sensor points. I blacked out the serial numbers and didn't upload the building plan, because it has personal data on it.
- Started working with branches and pull requests, and tagged the end of stage 1.

## November 17, 2026

- Started the project and this repository.
- Surveyed the small cold room that broke down: controller, compressor, condenser, evaporator.
- Wrote the requirements, a first architecture, the roadmap and a testing plan.
- In the evening I found out the small room is going to be taken down, and a much larger one (106 m2) replaces it. Changed the target of the project to the new room.

## November 9, 2026

- My dad found the cold room broken. It had stopped the day before, on the one day I didn't go to check it. We lost about 2000 euros of goods. This is why I started the project.
