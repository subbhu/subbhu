# tevis_slot_watcher.py

Polls a Tevis (ekom21) appointment booking page for the earliest bookable
date in a target month and emails an alert when one appears.

## Setup

```
pip install requests beautifulsoup4
```

Set SMTP credentials as environment variables (e.g. a Gmail app password) --
**never** pass credentials as command-line arguments and **never** commit
them to this repo:

```
export SMTP_HOST=smtp.gmail.com
export SMTP_PORT=587
export SMTP_USER=your_sender@gmail.com
export SMTP_PASSWORD=your_app_password
export EMAIL_FROM=your_sender@gmail.com
```

If you use a `.env` file to load these locally, it's already covered by
`.gitignore` at the repo root -- do not remove that entry.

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
`tevis.ekom21.de` -- this domain is blocked from the Claude Code remote
execution environment's network egress proxy, so polling must run
somewhere else (your own machine, a small VPS, etc.).

## Security guardrails built into the script

- **No secrets via CLI.** SMTP credentials are read only from environment
  variables, never accepted as `--flags`, so they never end up in shell
  history, `ps` output, or process listings.
- **Host allowlist.** Only `tevis.ekom21.de` may be fetched, regardless of
  what `--url` is passed, so the script can't be repurposed as an
  open SSRF-style fetcher against arbitrary URLs.
- **HTTPS only.** Non-HTTPS URLs are rejected outright.
- **Redacted error output.** Any configured secret value is stripped out
  of exception text before it's printed, so a network/proxy error can't
  accidentally echo a password.
- **No content persistence or leakage.** The full HTML response is never
  logged, written to disk, or included in the alert email -- only the
  matched date and the (allowlisted) URL are emailed. No cookies, session
  tokens, or personal data are stored.
- **Rate-limit floor.** A minimum 5-minute poll interval is enforced to
  avoid hammering a public government service.
- **Detection only.** The script never submits a booking or fills a form
  -- it only detects availability and alerts you, so there's no
  personal/identifying data collected or transmitted beyond the single
  outbound email you configure.

## Notes

- The parser looks for calendar day elements with a `data-date` attribute
  and a "buchbar" (bookable) CSS class, which is the common pattern for
  Tevis/eKom21 booking calendars. If the site's markup differs, inspect
  the live page's HTML and adjust `find_bookable_dates()` accordingly.
- Frankfurt's Ausländerbehörde reportedly releases new slots on weekdays
  around 6:00 AM, with the coming week's slots opening Mondays around
  8:00 AM, so polling around those times may be more effective than a
  flat 30-minute interval.
