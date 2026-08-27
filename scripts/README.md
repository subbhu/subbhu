# tevis_slot_watcher.py

Polls a Tevis (ekom21) appointment booking page for the earliest bookable
date in a target month and emails an alert when one appears.

## Setup

```
pip install requests beautifulsoup4
```

Set SMTP credentials as environment variables (e.g. a Gmail app password):

```
export SMTP_HOST=smtp.gmail.com
export SMTP_PORT=587
export SMTP_USER=your_sender@gmail.com
export SMTP_PASSWORD=your_app_password
export EMAIL_FROM=your_sender@gmail.com
```

## Usage

```
# Offline self-test, no network needed
python3 scripts/tevis_slot_watcher.py --dry-run

# Single live check
python3 scripts/tevis_slot_watcher.py --once --month 2026-09

# Poll every 30 minutes until a slot is found
python3 scripts/tevis_slot_watcher.py --interval 1800 --month 2026-09
```

Run it from a machine/cron job with real network access to
`tevis.ekom21.de` — this domain is blocked from the Claude Code remote
execution environment's network egress proxy, so polling must run
somewhere else (your own machine, a small VPS, etc.).

## Notes

- The parser looks for calendar day elements with a `data-date` attribute
  and a "buchbar" (bookable) CSS class, which is the common pattern for
  Tevis/eKom21 booking calendars. If the site's markup differs, inspect
  the live page's HTML and adjust `find_bookable_dates()` accordingly.
- This only detects and alerts on availability — it does not complete the
  booking automatically. Frankfurt's Ausländerbehörde system reportedly
  releases new slots on weekdays around 6:00 AM, with the coming week's
  slots opening Mondays around 8:00 AM, so polling around those times may
  be more effective than a flat 30-minute interval.
