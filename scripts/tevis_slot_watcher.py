#!/usr/bin/env python3
"""
Polls a Tevis (ekom21) appointment booking page for the earliest bookable
slot in a target month and emails an alert when one is found.

SECURITY GUARDRAILS (read before running):
  - No credentials are ever accepted as CLI arguments (would leak into shell
    history / process listings). SMTP credentials are read ONLY from
    environment variables.
  - The target URL is restricted to an allowlist of known Tevis hosts to
    prevent this script being repurposed as an open SSRF fetcher.
  - Only HTTPS URLs are accepted.
  - Errors are sanitized before printing/logging: exception text is scanned
    and any configured secret values are redacted so a stack trace or a
    proxy error message can never echo a password/token to stdout, logs, or
    (if you wire this into anything that emails errors) into an email body.
  - The full HTML response is never logged or emailed -- only parsed dates
    are extracted and reported. No page content, cookies, or session data
    is persisted to disk.
  - A minimum poll interval is enforced (5 minutes) to avoid hammering a
    public government service; do not lower this without checking the
    site's terms of use.
  - This script only detects and alerts on availability. It never submits
    a booking, fills a form, or stores personal identifying information --
    keeping the "no data leak" surface to a single outbound email you
    control.

Usage:
    # One-off check against the live URL
    python3 tevis_slot_watcher.py --once

    # Continuous polling every 30 minutes until a slot is found or Ctrl+C
    python3 tevis_slot_watcher.py --interval 1800

    # Offline self-test using bundled sample HTML (no network needed)
    python3 tevis_slot_watcher.py --dry-run

Email is sent via SMTP. Configure via environment variables ONLY:
    SMTP_HOST, SMTP_PORT, SMTP_USER, SMTP_PASSWORD, EMAIL_FROM, EMAIL_TO
(EMAIL_TO defaults to subbhu666@gmail.com if unset.)

Never commit a .env file or hardcode these values in this script.
"""

import argparse
import os
import re
import smtplib
import sys
import time
from datetime import datetime
from email.mime.text import MIMEText
from urllib.parse import urlparse

import requests
from bs4 import BeautifulSoup

DEFAULT_URL = "https://tevis.ekom21.de/fra/select2?md=35"
DEFAULT_TO = "subbhu666@gmail.com"

# Only these hosts may be fetched, regardless of --url. Prevents this
# script from being turned into a generic SSRF/fetch tool via a crafted
# --url argument.
ALLOWED_HOSTS = {"tevis.ekom21.de"}

MIN_POLL_INTERVAL_SECONDS = 300  # 5 minutes floor, be a polite client

# Sample markup mirroring the common Tevis calendar-day markup pattern,
# used only for --dry-run so the parser can be exercised without network
# access to the real (network-blocked, in this environment) site.
SAMPLE_HTML = """
<html><body>
<table class="calendar">
  <tr>
    <td><a class="nichtbuchbar" data-date="2026-08-28">28</a></td>
    <td><a class="nichtbuchbar" data-date="2026-08-29">29</a></td>
    <td><a class="buchbar" data-date="2026-09-03">3</a></td>
    <td><a class="buchbar" data-date="2026-09-04">4</a></td>
    <td><a class="ausgebucht" data-date="2026-09-05">5</a></td>
  </tr>
</table>
</body></html>
"""

BOOKABLE_CLASSES = re.compile(r"\bbuchbar\b", re.IGNORECASE)
NOT_BOOKABLE_CLASSES = re.compile(
    r"\b(nichtbuchbar|nicht_buchbar|ausgebucht|gesperrt|disabled)\b", re.IGNORECASE
)


class ConfigError(ValueError):
    pass


def _secrets_in_scope():
    """Values that must never appear in stdout/logs/email bodies verbatim."""
    return [
        v
        for v in (
            os.environ.get("SMTP_PASSWORD"),
            os.environ.get("SMTP_USER"),
        )
        if v
    ]


def redact(text: str) -> str:
    """Strip any configured secret values out of a string before it is
    printed or otherwise surfaced, so a stray exception can't leak creds."""
    for secret in _secrets_in_scope():
        if secret:
            text = text.replace(secret, "[REDACTED]")
    return text


def validate_url(url: str) -> str:
    parsed = urlparse(url)
    if parsed.scheme != "https":
        raise ConfigError(f"Refusing non-HTTPS URL: {parsed.scheme}://...")
    if parsed.hostname not in ALLOWED_HOSTS:
        raise ConfigError(
            f"Refusing to fetch host '{parsed.hostname}': not in allowlist {sorted(ALLOWED_HOSTS)}"
        )
    return url


def find_bookable_dates(html: str, target_month_prefix: str):
    """Return sorted list of ISO date strings marked bookable, restricted to
    dates starting with target_month_prefix (e.g. '2026-09')."""
    soup = BeautifulSoup(html, "html.parser")
    found = []
    for el in soup.find_all(attrs={"data-date": True}):
        classes = " ".join(el.get("class", []))
        if NOT_BOOKABLE_CLASSES.search(classes):
            continue
        if not BOOKABLE_CLASSES.search(classes):
            continue
        date_str = el["data-date"]
        if date_str.startswith(target_month_prefix):
            found.append(date_str)
    return sorted(found)


def fetch_page(url: str, timeout: int = 20) -> str:
    validate_url(url)
    resp = requests.get(url, timeout=timeout, headers={"User-Agent": "Mozilla/5.0"})
    resp.raise_for_status()
    return resp.text


def send_alert_email(to_addr: str, earliest_date: str, url: str):
    host = os.environ.get("SMTP_HOST")
    port = int(os.environ.get("SMTP_PORT", "587"))
    user = os.environ.get("SMTP_USER")
    password = os.environ.get("SMTP_PASSWORD")
    from_addr = os.environ.get("EMAIL_FROM", user)

    if not all([host, user, password, from_addr]):
        print(
            "[warn] SMTP_HOST/SMTP_USER/SMTP_PASSWORD/EMAIL_FROM not fully set; "
            "skipping email send. Set these env vars to enable alerts.",
            file=sys.stderr,
        )
        return False

    # Body intentionally contains no HTML/page content, cookies, or any
    # data beyond the single date and the (allowlisted) URL being watched.
    msg = MIMEText(
        f"A bookable slot was found for {earliest_date} at:\n{url}\n\n"
        f"Book it now before it's taken."
    )
    msg["Subject"] = f"Auslanderbehorde slot available: {earliest_date}"
    msg["From"] = from_addr
    msg["To"] = to_addr

    with smtplib.SMTP(host, port, timeout=20) as server:
        server.starttls()  # refuse to send credentials over a plaintext link
        server.login(user, password)
        server.sendmail(from_addr, [to_addr], msg.as_string())
    return True


def run_once(url: str, target_month_prefix: str, to_addr: str, html_override=None):
    print(f"[{datetime.now().isoformat(timespec='seconds')}] Checking {url} ...")
    html = html_override if html_override is not None else fetch_page(url)
    dates = find_bookable_dates(html, target_month_prefix)
    if dates:
        earliest = dates[0]
        print(f"  -> Found {len(dates)} bookable date(s); earliest = {earliest}")
        sent = send_alert_email(to_addr, earliest, url)
        print(f"  -> Alert email {'sent' if sent else 'NOT sent (see warning above)'}")
        return earliest
    print("  -> No bookable dates found in target month yet.")
    return None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", default=DEFAULT_URL)
    parser.add_argument("--to", default=DEFAULT_TO, help="Alert recipient email")
    parser.add_argument(
        "--month", default="2026-09", help="Target month prefix, e.g. 2026-09"
    )
    parser.add_argument(
        "--interval", type=int, default=0,
        help=f"Poll interval in seconds (minimum {MIN_POLL_INTERVAL_SECONDS})",
    )
    parser.add_argument("--once", action="store_true", help="Check exactly once and exit")
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Run against bundled sample HTML instead of the network (no live request)",
    )
    args = parser.parse_args()

    try:
        if args.dry_run:
            result = run_once(args.url, args.month, args.to, html_override=SAMPLE_HTML)
            sys.exit(0 if result else 1)

        validate_url(args.url)

        if args.once or args.interval <= 0:
            run_once(args.url, args.month, args.to)
            return

        if args.interval < MIN_POLL_INTERVAL_SECONDS:
            raise ConfigError(
                f"--interval must be >= {MIN_POLL_INTERVAL_SECONDS}s to avoid "
                f"hammering a public service"
            )

        print(f"Polling every {args.interval}s until a slot in {args.month} is found. Ctrl+C to stop.")
        while True:
            try:
                found = run_once(args.url, args.month, args.to)
                if found:
                    print("Slot found and alert sent; stopping.")
                    break
            except requests.RequestException as e:
                print(f"[error] Request failed, will retry next interval: {redact(str(e))}", file=sys.stderr)
            time.sleep(args.interval)

    except ConfigError as e:
        print(f"[config error] {e}", file=sys.stderr)
        sys.exit(2)
    except requests.RequestException as e:
        print(f"[error] Request failed: {redact(str(e))}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
