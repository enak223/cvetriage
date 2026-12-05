// CVETriage - Parse XML
// Parses Nmap XML into one item per open service with a known product/version,
// and builds the NVD lookup for it:
//   1. CPE match (preferred): NVD applies each CVE's affected-version ranges, so
//      only CVEs that really affect this version come back (cpeName + isVulnerable).
//   2. Keyword match (fallback): used only when no trustworthy CPE can be built.
//      Can return CVEs already fixed in this version, so the report flags it.
// Fails loudly if the Nmap scan itself failed, so a broken scan shows as a red
// execution instead of flowing downstream as a fake "service".
// Tags every service with its host's OS (hostOs), because NVD's CPE match ignores the
// platform: OpenSSH 9.5 on Windows still matches Linux-only CVEs such as CVE-2024-6387.
const input = $input.first().json;
const stdout = input.stdout || '';

if (input.code !== 0) {
  throw new Error(`Nmap scan failed (exit code ${input.code}): ${(input.stderr || '').slice(0, 300)}`);
}

const NVD_API = 'https://services.nvd.nist.gov/rest/json/cves/2.0';

// Nmap product name (lowercase) -> NVD "vendor:product".
// Only add entries after checking NVD returns results for them.
// aiohttp is mapped by hand because Nmap reports its CPE as python:python.
const CPE_MAP = {
  'openssh': 'openbsd:openssh',
  'aiohttp': 'aiohttp:aiohttp',
  'apache httpd': 'apache:http_server',
};

function extractAttr(tag, attr) {
  const match = tag.match(new RegExp(`\\b${attr}="([^"]*)"`));
  return match ? match[1] : '';
}

// "10.2p1 Ubuntu 2ubuntu3.8" -> "10.2p1"
// "for_Windows_9.5" (Win32-OpenSSH) -> "9.5": NVD only knows upstream version numbers,
// and the raw string matched 3 CVEs instead of 35.
function cleanVersion(version) {
  return (version.split(/\s+/)[0] || '').replace(/^for_windows_/i, '').trim();
}

// Works out the host's OS from every open port, not just the ones we look up.
// 1. Nmap's ostype on any service (e.g. Windows RPC says "Windows"); most common wins.
// 2. Fallback hints in version/extrainfo: "for_Windows_9.5" (Win32-OpenSSH) or "Ubuntu Linux".
function detectHostOs(portBlocks) {
  const votes = {};
  let hint = '';
  for (const pb of portBlocks) {
    if (!pb.includes('state="open"')) continue;
    const tag = (pb.match(/<service [^>]*>/) || [''])[0];
    const ostype = extractAttr(tag, 'ostype');
    if (ostype) votes[ostype] = (votes[ostype] || 0) + 1;
    const text = `${extractAttr(tag, 'version')} ${extractAttr(tag, 'extrainfo')}`;
    if (!hint && /for_windows|windows/i.test(text)) hint = 'Windows';
    if (!hint && /ubuntu|debian|linux|el\d|fedora|alpine/i.test(text)) hint = 'Linux';
  }
  const best = Object.entries(votes).sort((a, b) => b[1] - a[1])[0];
  return best ? best[0] : (hint || 'unknown');
}

// Builds a CPE 2.3 name, or '' if it can't be trusted.
function buildCpe(product, version, nmapCpes) {
  const v = cleanVersion(version);
  if (!/^[A-Za-z0-9._-]+$/.test(v)) return '';          // odd characters: don't guess
  const mapped = CPE_MAP[product.toLowerCase()];
  if (mapped) return `cpe:2.3:a:${mapped}:${v}:*:*:*:*:*:*:*`;

  // Otherwise trust Nmap's own CPE only if it names this product and carries a version.
  // Nmap uses CPE 2.2 format: cpe:/a:vendor:product:version[:update]
  for (const c of nmapCpes) {
    const parts = c.replace(/^cpe:\//, '').split(':');
    const [part, vendor, prod, ver, update] = parts;
    if (part !== 'a' || !vendor || !prod || !ver) continue;
    if (!product.toLowerCase().includes(prod.toLowerCase().replace(/_/g, ' '))) continue;
    return `cpe:2.3:a:${vendor}:${prod}:${ver}:${update || '*'}:*:*:*:*:*:*`;
  }
  return '';
}

const results = [];
const hostBlocks = stdout.match(/<host[\s\S]*?<\/host>/g) || [];

for (const hostBlock of hostBlocks) {
  if (!hostBlock.includes('state="up"')) continue;

  const addrMatch = hostBlock.match(/<address addr="([^"]+)" addrtype="ipv4"/);
  const ip = addrMatch ? addrMatch[1] : 'unknown';

  const hostnameMatch = hostBlock.match(/<hostname name="([^"]+)"/);
  const hostname = hostnameMatch ? hostnameMatch[1] : '';

  const portBlocks = hostBlock.match(/<port[\s\S]*?<\/port>/g) || [];
  const hostOs = detectHostOs(portBlocks);

  for (const portBlock of portBlocks) {
    if (!portBlock.includes('state="open"')) continue;

    const serviceTag = (portBlock.match(/<service [^>]*>/) || [''])[0];
    const protocol  = extractAttr(portBlock, 'protocol');
    const portid    = extractAttr(portBlock, 'portid');
    const service   = extractAttr(serviceTag, 'name');
    const product   = extractAttr(serviceTag, 'product');
    const version   = extractAttr(serviceTag, 'version');
    const extrainfo = extractAttr(serviceTag, 'extrainfo');
    const nmapCpes  = [...portBlock.matchAll(/<cpe>(.*?)<\/cpe>/g)].map(m => m[1]);

    // Skip services missing a product or a version: without both, NVD returns
    // noise (a bare "nginx" matched 497 CVEs back to 2009)
    if (!product || !version) continue;

    const cpeName = buildCpe(product, version, nmapCpes);
    const nvdKeyword = `${product} ${cleanVersion(version)}`.trim();
    const matchMethod = cpeName ? 'cpe' : 'keyword';
    const nvdUrl = cpeName
      ? `${NVD_API}?cpeName=${encodeURIComponent(cpeName)}&isVulnerable`
      : `${NVD_API}?keywordSearch=${encodeURIComponent(nvdKeyword)}`;

    // Distro builds (e.g. "10.2p1 Ubuntu 2ubuntu3.8") get security fixes backported
    // without changing the upstream version, so some matched CVEs may already be patched.
    const distroPackage = /ubuntu|debian|el\d|fedora|alpine/i.test(version + ' ' + extrainfo);

    results.push({
      json: {
        ip,
        hostname,
        hostOs,
        protocol,
        port:      parseInt(portid, 10),
        service,
        product,
        version,
        extrainfo,
        cpe:       nmapCpes.join(' '),
        cpeName,
        matchMethod,
        distroPackage,
        nvdKeyword,
        nvdUrl,
        serviceId: `${ip}:${portid}/${protocol}`,
        scannedAt: new Date().toISOString(),
      }
    });
  }
}

// No services worth looking up: send nothing downstream (no NVD lookup, no AI triage).
return results;
