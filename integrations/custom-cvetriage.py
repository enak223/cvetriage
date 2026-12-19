#!/usr/bin/env python3
"""
Wazuh custom integration: CVETriage second trigger.

wazuh-integratord calls the companion wrapper (custom-cvetriage) which runs this
script with:
    argv[1] = path to a JSON file holding the single alert
    argv[2] = api key (unused here)
    argv[3] = hook_url (the n8n webhook, from ossec.conf <hook_url>)

It POSTs the alert JSON to the n8n webhook, which derives the alerting host and
runs a targeted CVETriage scan of it. Fire-and-forget: n8n responds immediately.
"""
import json
import sys
import urllib.request


def main():
    if len(sys.argv) < 4:
        print("custom-cvetriage: missing args (alert_file, api_key, hook_url)", file=sys.stderr)
        return 1
    alert_file, hook_url = sys.argv[1], sys.argv[3]
    try:
        with open(alert_file, encoding="utf-8") as fh:
            alert = json.load(fh)
    except Exception as exc:
        print(f"custom-cvetriage: cannot read alert {alert_file}: {exc}", file=sys.stderr)
        return 1

    data = json.dumps(alert).encode("utf-8")
    req = urllib.request.Request(
        hook_url, data=data,
        headers={"Content-Type": "application/json", "User-Agent": "wazuh-cvetriage/1.0"},
        method="POST")
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            print(f"custom-cvetriage: posted alert to {hook_url} ({resp.status})", file=sys.stderr)
    except Exception as exc:
        print(f"custom-cvetriage: POST to {hook_url} failed: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
