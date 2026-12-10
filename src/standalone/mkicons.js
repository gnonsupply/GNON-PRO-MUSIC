const { chromium } = require('playwright');
const fs = require('fs');
const svg = (pad) => `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512" width="512" height="512">
<rect width="512" height="512" fill="#0A0A0C"/>
<g transform="translate(256 256) scale(${pad}) translate(-256 -256)">
<circle cx="256" cy="256" r="170" fill="#D4FF3A"/>
<g fill="#050507">
<rect x="198" y="226" width="26" height="60" rx="13"/>
<rect x="243" y="190" width="26" height="132" rx="13"/>
<rect x="288" y="212" width="26" height="88" rx="13"/>
</g></g></svg>`;
(async () => {
  const b = await chromium.launch();
  const jobs = [['icon-512.png', 512, 1], ['icon-192.png', 192, 1], ['icon-180.png', 180, 1], ['icon-maskable-512.png', 512, 0.78]];
  for (const [f, size, pad] of jobs) {
    const p = await b.newPage({ viewport: { width: size, height: size }, deviceScaleFactor: 1 });
    await p.setContent('<body style="margin:0;background:#0A0A0C">' + svg(pad).replace('width="512" height="512"', 'width="' + size + '" height="' + size + '"') + '</body>');
    await p.screenshot({ path: 'dist/' + f });
    await p.close();
  }
  await b.close();
})();
