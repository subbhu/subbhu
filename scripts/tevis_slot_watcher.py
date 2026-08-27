#!/usr/bin/env python3
"""
Polls a Tevis (ekom21) appointment booking page for the earliest bookable
slot in a target month and emails an alert when one is found.

Tevis pages expose bookable calendar days as anchor/button elements whose
class or attributes mark them "buchbar" (bookable) vs "ausgebucht"/"gesperrt"
(full/blocked). This script looks for those markers and reports the
earliest matching date it finds.

Usage:
    # One-off check against the live URL
    python3 tevis_slot_watcher.py --once

    # Continuous polling every 30 minutes until a slot is found or Ctrl+C
    python3 tevis_slot_watcher.py --interval 1800

    # Offline self-test using bundled sample HTML (no network needed)
    python3 tevis_slot_watcher.py --dry-run

Email is sent via SMTP. Configure via environment variables:
    SMTP_HOST, SMTP_PORT, SMTP_USER, SMTP_PASSWORD, EMAIL_FROM, EMAIL_TO
(EMAIL_TO defaults to subbhu666@gmail.com if unset.)
"""

import argparse
import os
import re
import smtplib
import sys
import time
from datetime import datetime
from email.mime.text import MIMEText

import requests
from bs4 import BeautifulSoup

DEFAULT_URL = "https://tevis.ekom21.de/fra/select2?md=35"
DEFAULT_TO = "subbhu666@gmail.com"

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

    msg = MIMEText(
        f"A bookable slot was found for {earliest_date} at:\n{url}\n\n"
        f"Book it now before it's taken."
    )
    msg["Subject"] = f"Auslanderbehorde slot available: {earliest_date}"
    msg["From"] = from_addr
    msg["To"] = to_addr

    with smtplib.SMTP(host, port, timeout=20) as server:
        server.starttls()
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
        "--interval", type=int, default=0, help="Poll interval in seconds (e.g. 1800 for 30 min)"
    )
    parser.add_argument("--once", action="store_true", help="Check exactly once and exit")
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Run against bundled sample HTML instead of the network (no live request)",
    )
    args = parser.parse_args()

    if args.dry_run:
        result = run_once(args.url, args.month, args.to, html_override=SAMPLE_HTML)
        sys.exit(0 if result else 1)

    if args.once or args.interval <= 0:
        try:
            run_once(args.url, args.month, args.to)
        except requests.RequestException as e:
            print(f"[error] Request failed: {e}", file=sys.stderr)
            sys.exit(1)
        return

    print(f"Polling every {args.interval}s until a slot in {args.month} is found. Ctrl+C to stop.")
    while True:
        try:
            found = run_once(args.url, args.month, args.to)
            if found:
                print("Slot found and alert sent; stopping.")
                break
        except requests.RequestException as e:
            print(f"[error] Request failed, will retry next interval: {e}", file=sys.stderr)
        time.sleep(args.interval)


if __name__ == "__main__":
    main()
