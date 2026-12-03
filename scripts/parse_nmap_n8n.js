// CVETriage - Parse XML
// Parses Nmap XML into one item per open service with a known product/version.
// Fails loudly if the Nmap scan itself failed, so a broken scan shows as a red
// execution instead of flowing downstream as a fake "service".
const input = $input.first().json;
const stdout = input.stdout || '';

if (input.code !== 0) {
  throw new Error(`Nmap scan failed (exit code ${input.code}): ${(input.stderr || '').slice(0, 300)}`);
}

function extractAttr(tag, attr) {
  const match = tag.match(new RegExp(`${attr}="([^"]*)"`));
  return match ? match[1] : '';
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

  for (const portBlock of portBlocks) {
    if (!portBlock.includes('state="open"')) continue;

    const protocol  = extractAttr(portBlock, 'protocol');
    const portid    = extractAttr(portBlock, 'portid');
    const service   = extractAttr(portBlock, 'name');
    const product   = extractAttr(portBlock, 'product');
    const version   = extractAttr(portBlock, 'version');
    const extrainfo = extractAttr(portBlock, 'extrainfo');
    const cpe       = (portBlock.match(/<cpe>(.*?)<\/cpe>/) || [])[1] || '';
    const nvdKeyword = [product, version].filter(Boolean).join(' ').trim() || service;
    // Skip services missing a product or a version: NVD keyword search needs both
    // to return relevant CVEs (a bare "nginx" matched 497 CVEs back to 2009)
    if (!product || !version) continue;
    results.push({
      json: {
        ip,
        hostname,
        protocol,
        port:      parseInt(portid, 10),
        service,
        product,
        version,
        extrainfo,
        cpe,
        nvdKeyword,
        serviceId: `${ip}:${portid}/${protocol}`,
        scannedAt: new Date().toISOString(),
      }
    });
  }
}

// No services worth looking up: send nothing downstream (no NVD lookup, no AI triage).
return results;
