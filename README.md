# Football calendars in Sydney time (7am–10pm only)

Premier League and Champions League fixtures from [FotMob](https://www.fotmob.com), filtered to matches that **kick off between 7:00am and 10:00pm Sydney time**, so your calendar isn't full of 3am games.

## Subscribe in Google Calendar

1. Open Google Calendar on a computer.
2. Next to **Other calendars**, click **+** → **From URL**.
3. Paste one of these links and click **Add calendar**:

| Competition | Link |
| --- | --- |
| Premier League | `https://raw.githubusercontent.com/billyshub/football-ics-time-filter/main/calendars/premier_league.ics` |
| Champions League | `https://raw.githubusercontent.com/billyshub/football-ics-time-filter/main/calendars/champions_league.ics` |

Use the `https://` link as shown (not `webcal://`). Google can take up to a day to show changes after the files update.

## How the time filter works

- Each match's kick-off time is converted to **Sydney time** (`Australia/Sydney`), including daylight saving (AEDT/AEST), so the cutoff is correct all year.
- A match is kept if its **start time** is from **07:00 to 22:00 inclusive**.
  - Kept: 07:00, 22:00, anything in between.
  - Dropped: 06:59, 22:01, anything outside the window.
- Only the start time matters. A match starting at 21:30 that runs past 22:00 is still kept.

## How it updates

A GitHub Actions workflow (`.github/workflows/update-calendars.yml`) downloads the FotMob feeds, runs `filter_ics.py`, and saves the results in `calendars/`.

- **Schedule:** weekly, Monday 7am Sydney time (Sunday 20:00 UTC).
- **Manual run:** go to the **Actions** tab → *Update filtered calendars* → **Run workflow**.
- Fixture changes (e.g. TV reschedules) can take up to a week to appear unless you run it manually.

## Changing things

- **Different hours:** edit `--start` and `--end` in the workflow file (24-hour format, e.g. `--start 08:00 --end 23:00`).
- **Another league:** copy one of the `python3 filter_ics.py ...` lines in the workflow and change the FotMob league number (Premier League is `47`, Champions League is `42`) and the output filename.
- **Another time zone:** change `--tz` (e.g. `Australia/Perth`).

## Running it yourself

```
python3 filter_ics.py "https://pub.fotmob.com/prod/pub/api/v2/calendar/league/47.ics" \
  -o premier_league.ics --tz Australia/Sydney --start 07:00 --end 22:00
```

Needs Python 3.9+ and nothing else.
