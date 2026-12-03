#!/bin/sh
# Forced command for the CVETriage n8n SSH key: write-only report drop.
# Uses the LAST two words of SSH_ORIGINAL_COMMAND: "<cvetriage_report_<timestamp>Z.md> <base64 report>"
# (n8n's SSH node may prefix its own "cd <dir> &&", which is ignored.)
set -eu
dir="$HOME/cvetriage_reports"
cmd=${SSH_ORIGINAL_COMMAND:-}
data=${cmd##* }
rest=${cmd% *}
name=${rest##* }
reject() { echo "rejected: $1 (received: $(printf '%s' "$cmd" | cut -c1-40)...)"; exit 1; }
case "$name" in cvetriage_report_[0-9]*Z.md) ;; *) reject "bad filename";; esac
case "$name" in *[!A-Za-z0-9_.-]*) reject "bad filename";; esac
case "$data" in ""|*[!A-Za-z0-9+/=]*) reject "bad data";; esac
printf '%s' "$data" | base64 -d > "$dir/$name"
cp "$dir/$name" "$dir/cvetriage_report.md"
echo "saved $name"
