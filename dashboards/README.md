# CVETriage — CVE trends dashboard

Timestamped history of High/Critical CVE findings, charted over time in OpenSearch
Dashboards (the Wazuh dashboard). Two moving parts:

1. **Indexing** — the workflow's `CVETriage - Index Payload` → `CVETriage - OpenSearch Index`
   nodes (fed from `Severity Filter`) write one document per CVE finding to the
   `cvetriage-findings` index.
2. **Dashboard** — `cvetriage-trends.ndjson`, a saved-objects bundle (index pattern +
   6 visualizations + dashboard) imported into OpenSearch Dashboards.

```
Severity Filter (High/Critical)
  └─ Index Payload (flatten to 1 doc/CVE, build _bulk)
       └─ OpenSearch Index (POST _bulk -> cvetriage-findings)
            └─ cvetriage-trends dashboard reads cvetriage-findings*
```

## Files
- `cvetriage_findings_mapping.json` — index mapping (`@timestamp` date, `cvss` float, the rest keyword).
- `build_trends_dashboard.py` — regenerates the NDJSON deterministically.
- `cvetriage-trends.ndjson` — the saved objects to import.

## Deploy

**1) Create the index with its mapping** (on the Wazuh indexer; adjust host/credentials):
```bash
curl -sk -u admin:<INDEXER_PASSWORD> -X PUT "https://localhost:9200/cvetriage-findings" \
  -H 'Content-Type: application/json' \
  --data-binary @dashboards/cvetriage_findings_mapping.json
```

**2) Point the workflow's `OpenSearch Index` node at the indexer.**
- URL: the `_bulk` endpoint reachable **from n8n** (e.g. `https://localhost:9200/_bulk` if n8n runs on
  the indexer host; otherwise the host's LAN IP or the indexer's Docker address).
- Create an n8n **Basic Auth** credential (indexer `admin` user) and attach it to the node.
- "Ignore SSL issues" is already set (`allowUnauthorizedCerts`) for the self-signed indexer cert.

**3) Import the dashboard** — OpenSearch Dashboards → **Stack Management → Saved Objects → Import** →
`cvetriage-trends.ndjson` (import with "automatically overwrite conflicts").

**4) Populate** — run a triage (scheduled, or trigger the Wazuh webhook). Each High/Critical finding
becomes a `cvetriage-findings` document; the dashboard's default window is the last 90 days.

> **Near-real-time note.** OpenSearch buffers new docs and only makes them searchable on the next
> refresh (default 1s), so a `_count` immediately after a write can read 0. The `OpenSearch Index`
> node appends `?refresh=wait_for` to the `_bulk` URL so each run's findings are searchable the
> moment it finishes. To check manually, `POST /cvetriage-findings/_refresh` first.

## Fields indexed per finding
`@timestamp`, `cve_id`, `cvss`, `severity` (High/Critical), `priority`, `host`, `host_os`,
`service`, `port`, `cvss_vector`, `summary`, `source` (`scheduled` or `wazuh`).

## Regenerate
```bash
python3 dashboards/build_trends_dashboard.py
```
