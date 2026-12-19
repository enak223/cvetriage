# Wazuh → CVETriage integration (second trigger)

Lets a **high-severity Wazuh alert** trigger a **targeted CVETriage run** of the alerting host,
on top of the existing 19:00 daily subnet scan. When a Wazuh alert at/above the configured level
fires, `wazuh-integratord` POSTs the alert JSON to the CVETriage n8n webhook; the workflow derives
the host IP (`agent.ip`, else `data.srcip`) and runs Nmap → NVD → AI triage against just that host.

```
Wazuh alert (level >= N)
   └─ wazuh-integratord → custom-cvetriage → POST alert JSON
        └─ n8n webhook  /webhook/cvetriage-wazuh
             └─ Wazuh Target (extract host IP) → Nmap (that host) → Parse → NVD → AI Triage → report
```

## Files
- `custom-cvetriage` — wrapper `wazuh-integratord` executes.
- `custom-cvetriage.py` — POSTs the alert JSON to the webhook.

## Deploy (on the Wazuh manager)

The single-node stack runs the manager in Docker (`single-node-wazuh.manager-1`), so the files go
**inside the container** and are owned by `wazuh:wazuh`, mode `750`:

```bash
C=single-node-wazuh.manager-1
docker cp integrations/custom-cvetriage      "$C":/var/ossec/integrations/custom-cvetriage
docker cp integrations/custom-cvetriage.py   "$C":/var/ossec/integrations/custom-cvetriage.py
docker exec "$C" chown root:wazuh /var/ossec/integrations/custom-cvetriage /var/ossec/integrations/custom-cvetriage.py
docker exec "$C" chmod 750       /var/ossec/integrations/custom-cvetriage /var/ossec/integrations/custom-cvetriage.py
```

Add to `/var/ossec/etc/ossec.conf` (inside the manager), then restart:

```xml
<integration>
  <name>custom-cvetriage</name>
  <hook_url>http://NN.NN.NN.NN:5678/webhook/cvetriage-wazuh</hook_url>
  <level>12</level>
  <alert_format>json</alert_format>
</integration>
```

- **`hook_url`** — the n8n webhook URL **reachable from inside the manager container**. n8n runs on
  the ubuntuai host, so use the host's LAN IP (not `127.0.0.1`, which is the container's own
  loopback). Confirm with `docker exec "$C" curl -s -o /dev/null -w '%{http_code}' <hook_url>`.
- **`level`** — minimum alert level that triggers a triage. `12` ≈ Tripwire's high-severity rules.
  Raise it, or add a `<group>` filter, if high-severity alerts are frequent (each one launches an
  Nmap scan of the host).
- The workflow must be **active** in n8n for the production `/webhook/` path to accept posts.

## Tuning notes
- One triage per qualifying alert. During an alert storm this means repeated scans of the same host;
  raise `<level>` or scope with `<group>` (e.g. a vulnerability or exploitation group) to taste.
- The webhook responds immediately (`onReceived`), so `wazuh-integratord` never blocks on the scan.
