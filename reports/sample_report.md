# CVETriage Report
**Generated:** 2026-12-04T00:18:55.831Z

---

## OpenSSH 10.2p1 Ubuntu 2ubuntu3.8 — 192.168.248.20:22

| CVE ID | CVSS | Priority | Summary |
|--------|------|----------|---------|
| CVE-2026-123158 | 8.1 | High | On Linux systems using musl libc without PAM, sshd may allow password authentication bypass when passwords are between 256 and 1024 characters due to misinterpretation of password hash strings. |
| CVE-2026-60002 | 7.7 | High | The OpenSSH client has a use-after-free vulnerability that can be triggered when a server changes its host key during a key re-exchange. |
| CVE-2026-35385 | 7.5 | High | When scp is run as root using the legacy protocol (-O) without the preserve mode flag (-p), downloaded files may be incorrectly installed with setuid or setgid permissions. |
| CVE-2023-51767 | 7 | High | OpenSSH is potentially vulnerable to row hammer attacks that could allow authentication bypass by flipping a single bit in the authenticated integer value in memory when using common types of DRAM. |

### Remediation Steps
- **CVE-2026-123158:** Check the distro security notice first; then upgrade OpenSSH to 10.6p2 or later via the Ubuntu package manager (apt-get update && apt-get upgrade openssh-server).
- **CVE-2026-60002:** Check the distro security notice first; then upgrade OpenSSH to 10.4 or later via the Ubuntu package manager (apt-get update && apt-get upgrade openssh-client).
- **CVE-2026-35385:** Check the distro security notice first; then upgrade OpenSSH to 10.3 or later via the Ubuntu package manager (apt-get update && apt-get upgrade openssh-client), and avoid using scp with -O as root.
- **CVE-2023-51767:** Check the distro security notice first; then apply available Ubuntu security patches via apt-get update && apt-get upgrade openssh-server, and consider mitigating at the hardware/hypervisor level by enabling ECC memory or row hammer mitigations.

---

## aiohttp 3.14.1 — 192.168.248.20:8888

| CVE ID | CVSS | Priority | Summary |
|--------|------|----------|---------|
| CVE-2026-69244 | 7.5 | High | An out-of-bounds heap read vulnerability in aiohttp's C response parser can be triggered by an attacker-controlled server sending a malformed HTTP response, potentially leading to information disclosure or crash. |
| CVE-2026-111064 | 7.5 | High | aiohttp lacks keepalive timeout enforcement during the initial phase of a request, allowing an attacker to hold idle connections open indefinitely and exhaust server connection capacity in a denial-of-service attack. |
| CVE-2026-111066 | 7.5 | High | aiohttp's multipart request processing retains an unbounded number of open file descriptors, enabling an unauthenticated attacker to exhaust file descriptors via specially crafted multipart requests and cause a denial of service. |
| CVE-2026-123817 | 7.5 | High | aiohttp's WebSocket reader retains a separate bytes object per transport read while reassembling incomplete frames, allowing a malicious peer to cause excessive memory consumption by splitting frames into many tiny reads. |
| CVE-2026-128124 | 7.5 | High | aiohttp's Application.add_domain() converts wildcard characters into greedy regular expressions, allowing a domain mask with multiple wildcards to take polynomial time to reject a long input, enabling a ReDoS denial-of-service attack. |

### Remediation Steps
- **CVE-2026-69244:** Upgrade aiohttp to version 3.14.3 or later to resolve this out-of-bounds heap read vulnerability.
- **CVE-2026-111064:** Upgrade aiohttp to version 3.14.4 or later to obtain proper keepalive timeout handling for the initial request phase.
- **CVE-2026-111066:** Upgrade aiohttp to version 3.14.4 or later to fix the unbounded file descriptor retention during multipart request processing.
- **CVE-2026-123817:** Upgrade aiohttp to version 3.14.4 or later to address the memory exhaustion vulnerability in the WebSocket frame reassembly logic.
- **CVE-2026-128124:** Upgrade aiohttp to version 3.14.4 or later to fix the polynomial-time regular expression vulnerability in domain mask processing.

---

## OpenSSH for_Windows_9.5 — 192.168.248.129:22

| CVE ID | CVSS | Priority | Summary |
|--------|------|----------|---------|
| CVE-2024-6387 | 8.1 | High | A race condition in OpenSSH's sshd allows an unauthenticated remote attacker to potentially execute arbitrary code by exploiting unsafe signal handling when authentication times out. |
| CVE-2026-123158 | 8.1 | High | OpenSSH sshd before 10.6p2 on Linux with musl libc and without PAM is vulnerable to password authentication bypass due to misinterpretation of password hash strings for certain account configurations. |
| CVE-2026-60002 | 7.7 | High | The OpenSSH client before version 10.4 contains a use-after-free vulnerability that can be triggered when a server changes its host key during a key re-exchange. |
| CVE-2026-35385 | 7.5 | High | In OpenSSH before 10.3, files downloaded via scp as root using the legacy protocol (-O) without the preserve-mode flag (-p) may be installed with unintended setuid or setgid permissions. |
| CVE-2023-51767 | 7 | High | OpenSSH through 10.0 may be susceptible to row hammer attacks that could allow authentication bypass by flipping a single bit in the authenticated integer value in mm_answer_authpassword when common DRAM types are used. |

### Remediation Steps
- **CVE-2024-6387:** Upgrade OpenSSH to version 9.8p1 or later, or set 'LoginGraceTime 0' in sshd_config as a temporary mitigation (noting this may expose denial-of-service risk).
- **CVE-2026-123158:** Upgrade OpenSSH to version 10.6p2 or later, or enable PAM in your sshd configuration as a workaround.
- **CVE-2026-60002:** Upgrade OpenSSH to version 10.4 or later to eliminate the use-after-free condition in the client.
- **CVE-2026-35385:** Upgrade OpenSSH to version 10.3 or later, or avoid using scp as root with the -O flag without also specifying the -p flag.
- **CVE-2023-51767:** Apply available OpenSSH patches and implement hardware-level mitigations such as ECC memory, or use memory access rate limiting and privilege separation to reduce exposure.

---

## OpenSSH 10.2p1 Ubuntu 2ubuntu3.8 — 192.168.248.139:22

| CVE ID | CVSS | Priority | Summary |
|--------|------|----------|---------|
| CVE-2026-123158 | 8.1 | High | OpenSSH sshd before 10.6p2 on Linux with musl libc and without PAM is vulnerable to password authentication bypass for certain account configurations when passwords are between 256 and 1024 characters. |
| CVE-2026-60002 | 7.7 | High | The OpenSSH client before 10.4 is vulnerable to a use-after-free condition on the client side when a server changes its host key during a key re-exchange. |
| CVE-2026-35385 | 7.5 | High | In OpenSSH before 10.3, a file downloaded via scp as root using the legacy protocol (-O) without the preserve mode flag (-p) may be incorrectly installed with setuid or setgid permissions. |
| CVE-2023-51767 | 7 | High | OpenSSH through 10.0 may be susceptible to row hammer attacks allowing authentication bypass because the authenticated integer value in mm_answer_authpassword does not resist single-bit flips in certain DRAM types. |

### Remediation Steps
- **CVE-2026-123158:** Check the distro security notice first; then upgrade the openssh-server package to a version patched against this vulnerability or ensure PAM is enabled as a workaround.
- **CVE-2026-60002:** Check the distro security notice first; then upgrade the openssh-client package to a version that includes the fix for this use-after-free vulnerability.
- **CVE-2026-35385:** Check the distro security notice first; then upgrade the openssh package and avoid using scp with -O as root, or use the -p flag to preserve intended file permissions.
- **CVE-2023-51767:** Check the distro security notice first; then upgrade the openssh-server package and apply available hardware/firmware mitigations against row hammer attacks where possible.

---

## OpenSSH 10.6p1 Debian 1 — 192.168.248.130:22

| CVE ID | CVSS | Priority | Summary |
|--------|------|----------|---------|
| CVE-2023-51767 | 7 | High | OpenSSH may be vulnerable to row hammer DRAM bit-flip attacks that could allow authentication bypass by flipping a single bit in the authenticated integer value. |

### Remediation Steps
- **CVE-2023-51767:** Check the distro security notice first; apply the latest Debian security updates for OpenSSH and consider enabling memory error-correcting (ECC) RAM to mitigate hardware-level row hammer attacks.

---

