# 🔍 CVETriage
### Automated CVE Detection, Prioritization & Remediation Reporting

> *"Don't wait for the breach. Find the vulnerability first."*

[![Status](https://img.shields.io/badge/Status-Active%20Development-brightgreen?style=flat-square)](https://github.com/enak223)
[![Stack](https://img.shields.io/badge/Stack-Nmap%20%7C%20NVD%20API%20%7C%20n8n%20%7C%20Claude%20AI-blue?style=flat-square)](https://github.com/enak223)
[![Mode](https://img.shields.io/badge/Mode-Automated%20%7C%20Daily--Scan-orange?style=flat-square)](https://github.com/enak223)
[![License](https://img.shields.io/badge/License-MIT-lightgrey?style=flat-square)](LICENSE)

---

## 📌 Overview

**CVETriage** is an automated vulnerability management pipeline built for homelabs and small environments. It scans your network daily, enriches every detected service with CVE data from the National Vulnerability Database, and uses AI to prioritize findings and generate actionable remediation reports — all without manual intervention.

It answers three questions automatically:
- **What's exposed?** — Nmap scans the subnet and fingerprints every open port, service, and version across all live hosts.
- **How dangerous is it?** — NVD API v2.0 enriches each service with its CVE history and CVSS scores. Claude AI triages the findings and assigns priority: Critical, High, Medium, or Low.
- **How do we fix it?** — A structured markdown report is generated per scan with CVE IDs, CVSS scores, summaries, and one-sentence remediation steps for every Critical and High finding (CVSS ≥ 7.0).

No manual lookups. No spreadsheets. Just automated, AI-assisted vulnerability triage.

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│                       CVETRIAGE PIPELINE                            │
│                                                                     │
│  ┌──────────────┐      ┌──────────────┐     ┌──────────────────┐    │
│  │   SCAN       │────▶│   ENRICH     │────▶│    TRIAGE        │    │
│  │              │      │              │     │                  │    │
│  │ Nmap -sV -sC │      │ NVD API v2.0 │     │ Claude AI Agent  │    │
│  │ SSH to Kali  │      │ CVE Lookup   │     │ CVSS Prioritizer │    │
│  │ XML Output   │      │ CVSS Scoring │     │ Severity Filter  │    │
│  └──────────────┘      └──────────────┘     └──────────────────┘    │
│                                                     │               │
│  ┌──────────────┐      ┌──────────────┐     ┌───────▼──────────┐    │
│  │  DELIVER     │◀────│   BUILD      │◀────│    FILTER        │    │
│  │              │      │              │     │                  │    │
│  │ SSH to Host  │      │ Report       │     │ CVSS ≥ 7.0       │    │
│  │ Markdown     │      │ Builder      │     │ High + Critical  │    │
│  │ Daily Report │      │ CVE Table    │     │ Per-CVE (Code)   │    │
│  └──────────────┘      └──────────────┘     └──────────────────┘    │
│                                                                     │
│         ┌────────────────────────────────────────┐                  │
│         │        DAILY AUTOMATED SCHEDULE        │                  │
│         │   Triggers at 19:00 ET — zero touch    │                  │
│         │   n8n orchestrates the full pipeline   │                  │
│         └────────────────────────────────────────┘                  │
└─────────────────────────────────────────────────────────────────────┘
```

**Data Flow:**
```
Schedule Trigger (19:00 daily, America/New_York)
    └──▶ SSH → Kali Linux: nmap -n -sV -sC -oX scan.xml 192.168.248.0/24
             └──▶ Parse XML: one item per service with product AND version (fails loudly if Nmap failed)
                      │          builds a CPE 2.3 name per service (keyword search only as fallback)
                      └──▶ Loop Services ──loop──▶ NVD API v2.0 (cpeName + isVulnerable)
                               ▲                        └──▶ Claude AI: top 5 CVEs by CVSS → priority + remediation
                               └────────────────────────────────┘
                      └──done──▶ Severity Filter: keep CVEs with CVSS ≥ 7.0 (all services at once)
                                    └──▶ Report Builder: one markdown report per scan
                                             └──▶ Write File: timestamped filename + base64
                                                      └──▶ SSH (write-only key) → ubuntuai: save report
```

---

## 🧰 Tech Stack

| Component | Tool | Role |
|-----------|------|------|
| **Network Scanner** | Nmap 7.x | Service detection, version fingerprinting, XML output |
| **CVE Database** | NVD API v2.0 | CVE lookup, CVSS scoring, CPE matching |
| **AI Triage** | Claude Sonnet 4.6 (`claude-sonnet-4-6`) | CVE prioritization, remediation recommendations |
| **Orchestration** | n8n (self-hosted) | Pipeline scheduling, node chaining, loop logic |
| **SIEM** | Wazuh 4.x | Agent telemetry; high-severity alerts trigger a targeted triage ([integration](integrations/README.md)) |
| **Scanner Host** | Kali Linux | Nmap execution via SSH |
| **Report Storage** | ubuntuai host | Markdown report delivery via SSH (write-only forced-command key) |
| **Host OS** | Ubuntu 22.04 | Primary n8n orchestration host |
| **Virtualization** | VMware Workstation | Homelab multi-VM environment |

---

## ✨ Features

### 🔎 Automated Network Scanning
- Nmap runs daily at 19:00 ET via SSH to the Kali Linux VM — fully automated, no manual trigger needed
- Scheduled for the evening because the lab VMs run on a desktop that sleeps overnight: n8n does not catch up missed runs, so the original 02:00 schedule silently never fired. Verified with a test run fired by the schedule on 2026-12-03
- Service version detection (`-sV`) and default script scanning (`-sC`) for deep fingerprinting
- `-n` skips reverse DNS (Nmap 7.991 aborts in its DNS resolver without it)
- XML output parsed by a custom JavaScript Code node into structured host/port/service/version objects
- Fails loudly: a non-zero Nmap exit code stops the run with an error instead of producing an empty "service"
- Only services with both a product and a version are looked up — a bare product name (e.g. `nginx`) matches hundreds of unrelated CVEs

### 📋 NVD API v2.0 Enrichment
- **CPE matching:** the parser turns each service into a CPE 2.3 product ID (e.g. `cpe:2.3:a:aiohttp:aiohttp:3.14.1:*:*:*:*:*:*:*`) and queries NVD with `cpeName` + `isVulnerable`, so NVD applies each CVE's affected-version range and only CVEs that affect *this exact version* come back
- Product IDs come from a small verified map (OpenSSH, aiohttp, Apache httpd) or from Nmap's own CPE when it names the product and carries a version. Nmap reports aiohttp as `python:python`, so it is mapped by hand
- Version strings are cleaned before matching: `10.2p1 Ubuntu 2ubuntu3.8` → `10.2p1`, `for_Windows_9.5` → `9.5` (the raw Windows string matched 3 CVEs instead of 35)
- Keyword search (`product + version`) is kept only as a fallback when no trustworthy CPE can be built; the AI is told which method was used
- Why it matters: keyword search for aiohttp 3.14.1 returned 4 CVEs that were already *fixed in* 3.14.1 and missed the real ones. CPE matching returned 19 CVEs fixed in 3.14.2–3.14.4
- Only the 5 highest-scoring CVEs per service are sent to the AI, sorted in the prompt expression, with only ID, score, date and a 500-character description (≈13,800 tokens → a fraction of that)
- `CVE-2008-3844` (Red Hat's tampered 2008 packages) is excluded by ID: NVD attaches it to every OpenSSH version, so it topped every OpenSSH table
- Loop node processes services one at a time to stay within NVD rate limits
- **Platform-aware matching (v1.1):** NVD's version match ignores the OS. Its CPE data for CVE-2024-6387 lists `cpe:2.3:a:openbsd:openssh` on its own, with no Linux or glibc platform CPE, so OpenSSH 9.5 on Windows still matched Linux-only CVEs. The parser now tags every service with its host's OS (most common Nmap `ostype` across the host's open ports, e.g. Windows RPC/NetBIOS on .129; fallback hints like `for_Windows` or `Ubuntu Linux`). The AI marks each CVE `applicable` with a `platform_note` that names its source (the CVE description or the vendor advisory), and keeps it when unsure. A short ID list in the Severity Filter covers CVEs whose OS limit appears only in vendor advisories: CVE-2024-6387 (glibc-based Linux per Qualys; Microsoft confirmed Windows is not affected). Non-applicable CVEs are listed under **"Not applicable on this platform"** in the report instead of being dropped
- **Known limitation:** distro builds (Ubuntu/Debian) backport fixes without changing the upstream version, so those findings are flagged "Check the distro security notice first"

### 🤖 AI-Assisted Triage
- Claude Sonnet 4.6 (`claude-sonnet-4-6`) receives the ranked CVEs plus service context (match method, distro package, host OS) per iteration
- Assigns priority based on CVSS: Critical (9.0+), High (7.0–8.9), Medium (4.0–6.9), Low (below 4.0)
- Generates a one-sentence plain-English summary and remediation recommendation per CVE
- Returns structured JSON for downstream report building — no parsing ambiguity

### 🚨 Severity Filtering
- Code node filters each CVE by its numeric CVSS score — only CVEs at CVSS ≥ 7.0 (High and Critical) proceed to the report
- Services with no CVE at or above 7.0 are dropped; within a service, lower-scored CVEs are removed and the rest sorted by score
- Low-signal services (unrecognized, no version, zero NVD results) are suppressed before reaching the AI
- Prevents report bloat from informational findings that don't require immediate action

### 📄 Automated Report Delivery
- Report Builder Code node generates a structured markdown document with CVE tables and remediation steps
- One report per scan, built after the loop finishes, covering every service at or above CVSS 7.0
- Delivered via SSH to `/home/ubuntuai/cvetriage_reports/` as `cvetriage_report_<timestamp>Z.md` (history) plus `cvetriage_report.md` (latest)
- Sent as base64 to a forced-command script (`scripts/cvetriage-save.sh`), so CVE text with quotes or shell characters cannot break or inject into the write

---

## 📁 Project Structure

```
cvetriage/
├── README.md
│
├── workflows/
│   └── cvetriage_workflow.json       # n8n exportable workflow (import-ready)
│
├── scripts/
│   ├── parse_nmap_n8n.js             # Nmap XML parser — n8n Code node script
│   └── cvetriage-save.sh             # Forced command for the write-only report key
│
├── prompts/
│   └── triage_prompt.md              # AI Triage prompt (exact n8n expression)
│
└── reports/
    └── sample_report.md              # Example CVETriage output report
```

---

## ⚙️ Setup & Installation

### Prerequisites

```
- Ubuntu 26.04 (n8n orchestration host)
- n8n self-hosted via Docker
- Kali Linux VM with Nmap installed
- SSH access from n8n host to Kali VM
- SSH access from n8n host to report destination
- Anthropic API key (Claude Sonnet 4.6 (`claude-sonnet-4-6`))
- Network subnet to scan (192.168.248.0/24 or adjust to your environment)
```

### 1. Clone the Repository

```bash
git clone https://github.com/enak223/cvetriage.git
cd cvetriage
```

### 2. Create the Reports Directory and Write-Only Key

```bash
# Run on the report destination host (ubuntuai)
mkdir -p ~/cvetriage_reports ~/bin
install -m 700 scripts/cvetriage-save.sh ~/bin/cvetriage-save.sh
ssh-keygen -t ed25519 -N '' -C 'cvetriage-n8n write-only' -f ~/.ssh/cvetriage_n8n
# Lock the key to the save script (append only, never overwrite authorized_keys)
printf 'command="%s",restrict %s\n' "$HOME/bin/cvetriage-save.sh" "$(cat ~/.ssh/cvetriage_n8n.pub)" >> ~/.ssh/authorized_keys
```

The private key (`~/.ssh/cvetriage_n8n`) goes into the n8n credential below. The key can only save a
report named `cvetriage_report_<timestamp>Z.md` with base64 content; any other command is rejected.

### 3. Import n8n Workflow

```
- Open n8n → Workflows → Import from file
- Select workflows/cvetriage_workflow.json
- Configure credentials (see below)
- Activate the workflow
```

### 4. Configure Credentials in n8n

| Credential | Type | Used By |
|------------|------|---------|
| Kali SSH | SSH Password | CVETriage - Nmap Scan |
| CVETriage write-only key | SSH Private Key (user `ubuntuai`, host = Docker gateway of n8n) | CVETriage - Save to Disk |
| Anthropic API | API Key | CVETriage - AI Triage (Chat Model) |

### 5. Verify SSH Connectivity

```bash
# From ubuntuai — confirm Kali SSH is reachable
ssh kaliai@192.168.248.130

# Ensure SSH service is running on Kali
sudo systemctl enable ssh
sudo systemctl start ssh
```

### 6. Test the Pipeline

```
- Open the CVETriage workflow in n8n
- Click Execute workflow
- Every node should be green, and Save to Disk's output should read: saved cvetriage_report_<timestamp>Z.md
- Check /home/ubuntuai/cvetriage_reports/ for the timestamped report and cvetriage_report.md
```

---

## 🔧 n8n Pipeline Nodes

| # | Node | Type | Purpose |
|---|------|------|---------|
| 1 | CVETriage - Schedule | Schedule Trigger | Fires daily at 19:00 (workflow timezone America/New_York) |
| 2 | CVETriage - Nmap Scan | SSH | Runs Nmap on Kali — outputs XML to stdout |
| 3 | CVETriage - Parse XML | Code (JS) | Parses XML, requires product + version, builds CPE 2.3 name and NVD URL, errors if Nmap failed |
| 4 | CVETriage - Loop Services | Loop | Iterates one service per cycle |
| 5 | CVETriage - NVD Lookup | HTTP Request | GET `{{ $json.nvdUrl }}` (cpeName + isVulnerable, or keyword fallback) |
| 6 | CVETriage - AI Triage | AI Agent | Claude triages the top 5 CVEs by CVSS, returns priority JSON |
| 7 | CVETriage - Severity Filter | Code (JS) | Keeps CVEs with CVSS ≥ 7.0, per CVE |
| 8 | CVETriage - Report Builder | Code (JS) | Builds markdown CVE report |
| 9 | CVETriage - Write File | Code (JS) | Timestamped filename + base64 report |
| 10 | CVETriage - Save to Disk | SSH | Sends filename + base64 to the forced-command save script |

---

## 📊 Sample Output

```markdown
# CVETriage Report
**Generated:** 2026-12-03T15:04:57.300Z

---

## aiohttp 3.14.1 — 192.168.248.20:8888

| CVE ID | CVSS | Priority | Summary |
|--------|------|----------|---------|
| CVE-2026-69244 | 7.5 | High | An out-of-bounds heap read in aiohttp's C response parser can be triggered by a malformed server response, potentially allowing an attacker-controlled server to cause a crash or information disclosure. |
| CVE-2026-111064 | 7.5 | High | aiohttp lacks keepalive timeout enforcement during the initial phase of a request, allowing an attacker to hold idle connections open indefinitely and exhaust server connection capacity. |
| CVE-2026-111066 | 7.5 | High | aiohttp's multipart request processing retains an unbounded number of open file descriptors, allowing an unauthenticated attacker to exhaust file descriptors via specially crafted multipart requests. |
| CVE-2026-123817 | 7.5 | High | aiohttp's WebSocket reader retains a bytes object per transport read during frame reassembly, enabling a malicious peer to cause excessive memory consumption by splitting frames into many tiny reads. |
| CVE-2026-128124 | 7.5 | High | aiohttp's Application.add_domain() converts wildcard characters into greedy regex fragments, allowing a domain mask with multiple wildcards to consume polynomial time when rejecting long hostnames, leading to a ReDoS condition. |

### Remediation Steps
- **CVE-2026-69244:** Upgrade aiohttp to version 3.14.3 or later to resolve this out-of-bounds heap read vulnerability.
- **CVE-2026-111064:** Upgrade aiohttp to version 3.14.4 or later to ensure proper keepalive timeout handling from the start of a connection.
- **CVE-2026-111066:** Upgrade aiohttp to version 3.14.4 or later to fix unbounded file descriptor retention during multipart request processing.
- **CVE-2026-123817:** Upgrade aiohttp to version 3.14.4 or later to fix the WebSocket reader memory retention issue.
- **CVE-2026-128124:** Upgrade aiohttp to version 3.14.4 or later to address the polynomial-time regex evaluation vulnerability in domain mask handling.

---
```

---

## 🏠 Homelab Environment

```
┌─────────────────────────────────────────────────────────┐
│           CVETRIAGE HOMELAB — VMware Workstation        │
│                                                         │
│  VMnet: Host-Only (192.168.248.0/24)                    │
│                                                         │
│  ┌─────────────────────────────────────────────────┐    │
│  │  VM 1: ubuntuai — n8n Orchestration + Wazuh     │    │
│  │  IP: 192.168.248.20                             │    │
│  │  Role: n8n pipeline host, report storage        │    │
│  └─────────────────────────────────────────────────┘    │
│                                                         │
│  ┌─────────────────────────────────────────────────┐    │
│  │  VM 2: Kali Linux — Scanner                     │    │
│  │  IP: 192.168.248.130                            │    │
│  │  Role: Nmap execution via SSH                   │    │
│  └─────────────────────────────────────────────────┘    │
│                                                         │
│  ┌─────────────────────────────────────────────────┐    │
│  │  VM 3: Ubuntu Web Server — Scan Target          │    │
│  │  IP: 192.168.248.139                            │    │
│  │  Role: Passively scanned target                 │    │
│  └─────────────────────────────────────────────────┘    │
│                                                         │
│  ┌─────────────────────────────────────────────────┐    │
│  │  VM 4: Windows 11 — Scan Target                 │    │
│  │  IP: 192.168.248.128                            │    │
│  │  Role: Passively scanned target                 │    │
│  └─────────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────────┘
```

---

## 🔐 Security Notes

- CVETriage is **read-only** at the network level. Nmap scans are passive fingerprinting — no exploitation.
- API keys (Anthropic) are stored as n8n credentials — never committed to version control.
- Report delivery uses a dedicated SSH key locked by `command="…",restrict` in `authorized_keys`: it can only write a validated report file, never run commands.
- The Kali scan credential still uses password authentication within the homelab. Use key-based auth in production.
- NVD API v2.0 is used without an API key (public rate limit: 5 requests/30s). Add an NVD API key for higher throughput.
- **Authorized use only.** CVETriage must only be run against networks you own or have explicit written authorization to scan.

---

## 🗺️ Roadmap

| Phase | Feature | Status |
|-------|---------|--------|
| v1.0 | Nmap subnet scan via SSH to Kali Linux | ✅ Complete |
| v1.0 | Nmap XML parser — host/port/service/version extraction | ✅ Complete |
| v1.0 | NVD API v2.0 integration per detected service | ✅ Complete |
| v1.0 | AI triage via Claude Sonnet 4.6 (`claude-sonnet-4-6`) with CVSS prioritization | ✅ Complete |
| v1.0 | Severity filter — Critical findings only | ✅ Complete |
| v1.0.1 | Severity filter fixed — per-CVE CVSS ≥ 7.0 (High findings were being dropped) | ✅ Complete |
| v1.0 | Markdown remediation report generation | ✅ Complete |
| v1.0 | Automated report delivery to ubuntuai via SSH | ✅ Complete |
| v1.0 | Empty product/version filter — eliminate irrelevant CVE matches | ✅ Complete |
| v1.0 | GitHub repo with workflow export, scripts, prompts, and sample report | ✅ Complete |
| v1.0.1 | Nmap `-n` (scan was aborting in reverse DNS), fail-loud parser, product + version required | ✅ Complete |
| v1.0.1 | One report per scan (filter/report moved after the loop) | ✅ Complete |
| v1.0.1 | Write-only forced-command SSH key + base64 delivery (fixes quote/injection bug) | ✅ Complete |
| v1.0.1 | Store historical reports with timestamp-based filenames | ✅ Complete |
| v1.1 | CPE-based CVE matching (cpeName + isVulnerable, keyword fallback) | ✅ Complete |
| v1.1 | AI receives top 5 CVEs ranked by CVSS (was NVD order, ~13.8k tokens) | ✅ Complete |
| v1.1 | Distro-backport flag and CVE-2008-3844 exclusion | ✅ Complete |
| v1.1 | Schedule pinned to America/New_York and moved to 19:00 (host sleeps overnight; 02:00 runs never fired) | ✅ Complete |
| v1.1 | Windows 11 and Ubuntu web server in scan scope (already inside 192.168.248.0/24; confirmed 2026-12-03) | ✅ Complete |
| v1.1 | Platform-aware matching (no Linux-only CVEs on Windows hosts) | ✅ Complete |
| v1.2 | Integrate Wazuh alerts as a second CVE trigger source | ✅ Complete — high-sev alert → targeted host triage ([integrations/](integrations/README.md)) |
| v1.2 | Slack notification (incoming webhook) on Critical findings (CVSS ≥ 9.0) | ✅ Complete |
| v1.2 | Email notification on Critical findings | 🔲 Future |
| v1.3 | CVSS vector string parsed into plain-English attack-vector context per CVE (AV/AC/PR/UI/Scope/CIA; CVSS v3.0/3.1/4.0/2.0) | ✅ Complete |
| v1.4 | Build a dashboard to visualize CVE trends over time | ✅ Complete — findings indexed to OpenSearch + trend dashboard ([dashboards/](dashboards/README.md)) |

---

## 👤 Author

**Eliezer Fuentes** — Cybersecurity Professional

Threat Hunting | Vulnerability Management | SOC Automation | Offensive Security

[![GitHub](https://img.shields.io/badge/GitHub-enak223-181717?style=flat&logo=github)](https://github.com/enak223)
[![LinkedIn](https://img.shields.io/badge/LinkedIn-eliezerfuentes-0A66C2?style=flat&logo=linkedin)](https://www.linkedin.com/in/eliezerfuentes/)

---

> *Detect. Triage. Remediate.*
