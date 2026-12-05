# CVETriage Report
**Generated:** 2026-12-05T16:09:21.719Z

---

## OpenSSH 10.2p1 Ubuntu 2ubuntu3.8 — 192.168.248.20:22 (Linux)

| CVE ID | CVSS | Priority | Summary |
|--------|------|----------|---------|
| CVE-2026-60002 | 7.7 | High | The OpenSSH client (ssh) has a use-after-free vulnerability triggered when a server changes its host key during a key re-exchange. |
| CVE-2026-35385 | 7.5 | High | In OpenSSH before 10.3, scp running as root with -O (legacy protocol) and without -p may install downloaded files with setuid or setgid bits set, contrary to expected behavior. |
| CVE-2023-51767 | 7 | High | OpenSSH through 10.0 may be susceptible to row hammer DRAM bit-flip attacks that could bypass authentication, requiring attacker-victim co-location with the attacker having user privileges. |

### Remediation Steps
- **CVE-2026-60002:** Check the distro security notice first; if no Ubuntu patch is available, upgrade OpenSSH to 10.4 or later.
- **CVE-2026-35385:** Check the distro security notice first; if no Ubuntu patch is available, upgrade OpenSSH to 10.3 or later, or avoid using scp as root with the -O flag without -p.
- **CVE-2023-51767:** Check the distro security notice first; mitigate by ensuring strict physical and hypervisor-level isolation of the host, as the OpenSSH supplier disputes application-level responsibility for this hardware-based attack vector.

### Not applicable on this platform
- **CVE-2026-123158** (CVSS 8.1): CVE description explicitly limits this vulnerability to systems using musl libc without PAM (e.g., Alpine Linux); this host runs Ubuntu which uses glibc.

---

## aiohttp 3.14.1 — 192.168.248.20:8888 (Linux)

| CVE ID | CVSS | Priority | Summary |
|--------|------|----------|---------|
| CVE-2026-69244 | 7.5 | High | An out-of-bounds heap read in aiohttp's C response parser can be triggered by a malformed chunked response, causing a denial of service in the client. |
| CVE-2026-111064 | 7.5 | High | aiohttp lacks keepalive timeout enforcement during the initial phase of a request, allowing an attacker to hold idle connections open indefinitely and exhaust server connection capacity. |
| CVE-2026-111066 | 7.5 | High | aiohttp's multipart request processing retains an unbounded number of open file descriptors, allowing an unauthenticated attacker to exhaust file descriptors via specially crafted multipart requests. |
| CVE-2026-123817 | 7.5 | High | aiohttp's WebSocket reader retains excessive memory per transport read when reassembling incomplete frames, allowing a malicious peer to cause excessive memory consumption by splitting frames into many tiny reads. |
| CVE-2026-128124 | 7.5 | High | aiohttp's Application.add_domain() converts wildcard characters into greedy regex fragments, enabling a remote attacker to stall the event loop via polynomial-time regex evaluation with crafted Host headers against multi-wildcard domain masks. |

### Remediation Steps
- **CVE-2026-69244:** Upgrade aiohttp to version 3.14.3 or later to resolve this out-of-bounds read vulnerability.
- **CVE-2026-111064:** Upgrade aiohttp to version 3.14.4 or later where keepalive timeout handling during the initial request phase is implemented.
- **CVE-2026-111066:** Upgrade aiohttp to version 3.14.4 or later to fix the unbounded file descriptor retention in multipart request handling.
- **CVE-2026-123817:** Upgrade aiohttp to version 3.14.4 or later to address the WebSocket frame reassembly memory exhaustion vulnerability.
- **CVE-2026-128124:** Upgrade aiohttp to version 3.14.4 or later to fix the ReDoS vulnerability in wildcard domain mask processing.

---

## OpenSSH for_Windows_9.5 — 192.168.248.129:22 (Windows)

| CVE ID | CVSS | Priority | Summary |
|--------|------|----------|---------|
| CVE-2026-60002 | 7.7 | High | The OpenSSH client (ssh) before 10.4 has a use-after-free vulnerability triggered when a server changes its host key during key re-exchange, affecting the client side only. |
| CVE-2026-35385 | 7.5 | High | In OpenSSH before 10.3, files downloaded via scp as root using the legacy protocol (-O) without preserve mode (-p) may be installed with setuid or setgid bits, contrary to user expectations. |
| CVE-2023-51767 | 7 | High | OpenSSH through 10.0 may be susceptible to row hammer attacks allowing authentication bypass by flipping a single bit in the authenticated integer value, requiring attacker co-location and user privileges. |

### Remediation Steps
- **CVE-2026-60002:** Upgrade OpenSSH for Windows to version 10.4 or later to eliminate the use-after-free condition in the SSH client.
- **CVE-2026-35385:** Upgrade OpenSSH for Windows to version 10.3 or later, or avoid using scp with -O as root without the -p flag; note that setuid/setgid concepts differ on Windows but upgrading is still recommended.
- **CVE-2023-51767:** Upgrade OpenSSH for Windows to a version beyond 10.0 and ensure physical/hypervisor-level isolation of sensitive hosts to mitigate hardware-level row hammer attack vectors.

### Not applicable on this platform
- **CVE-2024-6387** (CVSS 8.1): regreSSHion affects glibc-based Linux (Qualys advisory); Microsoft confirmed Windows is not affected
- **CVE-2026-123158** (CVSS 8.1): CVE description explicitly limits the vulnerability to Linux with musl libc without PAM (e.g., Alpine Linux); this host runs Windows.

---

## OpenSSH 10.2p1 Ubuntu 2ubuntu3.8 — 192.168.248.139:22 (Linux)

| CVE ID | CVSS | Priority | Summary |
|--------|------|----------|---------|
| CVE-2026-60002 | 7.7 | High | The OpenSSH client (ssh) before 10.4 has a use-after-free vulnerability triggered when a server changes its host key during key re-exchange, affecting only the client side. |
| CVE-2026-35385 | 7.5 | High | In OpenSSH before 10.3, a file downloaded by scp as root using the legacy protocol (-O) without the preserve-mode flag (-p) may be inadvertently installed with setuid or setgid permissions. |
| CVE-2023-51767 | 7 | High | OpenSSH through 10.0 may be vulnerable to row hammer attacks allowing authentication bypass by flipping a single bit in the authenticated integer, applicable only in a co-location threat model where the attacker has user privileges on shared DRAM hardware. |

### Remediation Steps
- **CVE-2026-60002:** Check the distro security notice first; upgrade the openssh-client package to a version patched against CVE-2026-60002 via Ubuntu security updates.
- **CVE-2026-35385:** Check the distro security notice first; upgrade the openssh-client package to a patched version via Ubuntu security updates, or avoid using scp with -O as root without -p.
- **CVE-2023-51767:** Check the distro security notice first; mitigate by ensuring physical/hardware isolation of the host and monitoring for Ubuntu security advisories addressing this disputed hardware-level attack.

### Not applicable on this platform
- **CVE-2026-123158** (CVSS 8.1): CVE description explicitly states this affects Linux only when musl libc is used without PAM, citing Alpine Linux as the example; Ubuntu uses glibc with PAM, not musl.

---

## OpenSSH 10.6p1 Debian 1 — 192.168.248.130:22 (Linux)

| CVE ID | CVSS | Priority | Summary |
|--------|------|----------|---------|
| CVE-2023-51767 | 7 | High | OpenSSH may be vulnerable to row hammer DRAM bit-flip attacks that could allow authentication bypass under a co-location threat model where the attacker has user privileges on the same physical host. |

### Remediation Steps
- **CVE-2023-51767:** Check the distro security notice first; apply any available Debian security updates for openssh-server and consider mitigations at the hardware/hypervisor level (e.g., ECC RAM, disabling row-hammer-susceptible DRAM configurations).

---
