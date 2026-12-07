// Copy this file to secrets.h and fill in your own values.
// secrets.h is listed in .gitignore and must never be committed.
#pragma once

#define WIFI_SSID       "your-wifi-name"
#define WIFI_PASSWORD   "your-wifi-password"

// Optional second network (for example home + shop). Leave "" if not needed.
#define WIFI_SSID_2     ""
#define WIFI_PASSWORD_2 ""

// Token from @BotFather, looks like 1234567890:AA...
#define BOT_TOKEN       "PASTE_TOKEN_HERE"

// Only this Telegram chat may use the bot and gets the alerts.
// Leave 0 at first: the bot then answers any chat with its chat id only,
// so you can find yours by writing to the bot.
#define ALLOWED_CHAT_ID 0LL

// Optional: the laptop receiver (status page). Leave "" to disable.
#define RECEIVER_URL    ""

// Optional "board is gone" alarm: a ping URL from a service such as
// healthchecks.io (https://hc-ping.com/<uuid>). The board pings it every
// minute while the probe works; the service messages you when pings stop.
// Leave "" to disable. The URL is a secret: anyone with it can ping.
#define HEARTBEAT_URL   ""
