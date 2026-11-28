#!/usr/bin/env python3
"""Filter an .ics feed to events that START between two local times.

Usage:
  python3 filter_ics.py URL_OR_FILE [-o out.ics] [--tz Australia/Sydney]
                                    [--start 07:00] [--end 22:00]

Example (Premier League, Sydney time, 7am-10pm kick-offs):
  python3 filter_ics.py "https://pub.fotmob.com/prod/pub/api/v2/calendar/league/47.ics" \
      -o premier_league_sydney.ics

Standard library only (Python 3.9+).
"""
import argparse
import re
import urllib.request
from datetime import datetime, time, timezone
from zoneinfo import ZoneInfo


def load(src):
    if src.startswith("webcal://"):
        src = "https://" + src[len("webcal://"):]
    if src.startswith(("http://", "https://")):
        req = urllib.request.Request(src, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.read().decode("utf-8", errors="replace")
    with open(src, encoding="utf-8") as f:
        return f.read()


def unfold(text):
    # iCalendar lines wrapped with CRLF + space/tab are continuations
    return re.sub(r"\r?\n[ \t]", "", text)


def start_in_tz(event, tz):
    m = re.search(r"^DTSTART([^:\r\n]*):(\S+)", event, re.M)
    if not m:
        return None
    params, value = m.group(1), m.group(2)
    if "VALUE=DATE" in params and "T" not in value:
        return None  # all-day event, no kick-off time
    if value.endswith("Z"):
        dt = datetime.strptime(value, "%Y%m%dT%H%M%SZ").replace(tzinfo=timezone.utc)
    else:
        dt = datetime.strptime(value, "%Y%m%dT%H%M%S")
        tzid = re.search(r"TZID=([^;:]+)", params)
        dt = dt.replace(tzinfo=ZoneInfo(tzid.group(1)) if tzid else tz)
    return dt.astimezone(tz)


def parse_hhmm(s):
    h, m = s.split(":")
    return time(int(h), int(m))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("source")
    ap.add_argument("-o", "--output", default="filtered.ics")
    ap.add_argument("--tz", default="Australia/Sydney")
    ap.add_argument("--start", default="07:00")
    ap.add_argument("--end", default="22:00")
    a = ap.parse_args()

    tz = ZoneInfo(a.tz)
    lo, hi = parse_hhmm(a.start), parse_hhmm(a.end)

    text = unfold(load(a.source)).replace("\r\n", "\n")
    first = text.find("BEGIN:VEVENT")
    header = text[:first] if first != -1 else "BEGIN:VCALENDAR\n"
    events = re.findall(r"BEGIN:VEVENT.*?END:VEVENT", text, re.S)

    kept = []
    for ev in events:
        local = start_in_tz(ev, tz)
        if local is not None and lo <= local.time() <= hi:
            kept.append(ev)

    out = header + "\n".join(kept) + ("\n" if kept else "") + "END:VCALENDAR\n"
    with open(a.output, "w", encoding="utf-8", newline="") as f:
        f.write(out.replace("\n", "\r\n"))
    print(f"Kept {len(kept)} of {len(events)} events "
          f"({a.start}-{a.end} {a.tz}) -> {a.output}")


if __name__ == "__main__":
    main()
