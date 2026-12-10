const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch({ args: ['--autoplay-policy=no-user-gesture-required'] });
  const p = await (await b.newContext()).newPage();
  await p.goto('file://' + process.cwd() + '/dist/index.html'); await p.waitForTimeout(800);
  const styles = await p.evaluate(() => GNON.svc.styles);
  const out = [];
  for (const s of styles) {
    const r = await p.evaluate(async (style) => {
      const t0 = performance.now();
      const blob = await GNON.svc.renderInstrumental(style);
      const ms = performance.now() - t0;
      const buf = new DataView(await blob.arrayBuffer());
      const n = (buf.byteLength - 44) / 4, sr = buf.getUint32(24, true);
      const L = new Float32Array(n), R = new Float32Array(n);
      for (let i = 0; i < n; i++) { L[i] = buf.getInt16(44 + i * 4, true) / 32768; R[i] = buf.getInt16(46 + i * 4, true) / 32768; }
      let pk = 0, ss = 0, clip = 0, dc = 0, silent = 0;
      for (let i = 0; i < n; i++) { const a = Math.abs(L[i]); if (a > pk) pk = a; if (a >= 0.999) clip++; ss += L[i] * L[i]; dc += L[i]; if (a < 0.0005) silent++; }
      // espectro médio (FFT 8192, janelas Hann)
      const N = 8192, re = new Float32Array(N), im = new Float32Array(N);
      const fft = () => { // radix-2
        for (let i = 1, j = 0; i < N; i++) { let bit = N >> 1; for (; j & bit; bit >>= 1) j ^= bit; j ^= bit; if (i < j) { let t = re[i]; re[i] = re[j]; re[j] = t; t = im[i]; im[i] = im[j]; im[j] = t; } }
        for (let len = 2; len <= N; len <<= 1) { const ang = -2 * Math.PI / len, wr = Math.cos(ang), wi = Math.sin(ang); for (let i = 0; i < N; i += len) { let cr = 1, ci = 0; for (let k = 0; k < len / 2; k++) { const ur = re[i + k], ui = im[i + k], vr = re[i + k + len / 2] * cr - im[i + k + len / 2] * ci, vi = re[i + k + len / 2] * ci + im[i + k + len / 2] * cr; re[i + k] = ur + vr; im[i + k] = ui + vi; re[i + k + len / 2] = ur - vr; im[i + k + len / 2] = ui - vi; const nr = cr * wr - ci * wi; ci = cr * wi + ci * wr; cr = nr; } } }
      };
      const bands = [[20, 120], [120, 500], [500, 2000], [2000, 6000], [6000, 16000]], E = [0, 0, 0, 0, 0];
      let frames = 0;
      for (let st = 0; st + N < n; st += N * 2) {
        for (let i = 0; i < N; i++) { re[i] = L[st + i] * (0.5 - 0.5 * Math.cos(2 * Math.PI * i / N)); im[i] = 0; }
        fft(); frames++;
        for (let k = 1; k < N / 2; k++) { const f = k * sr / N, m = re[k] * re[k] + im[k] * im[k]; for (let q = 0; q < 5; q++) if (f >= bands[q][0] && f < bands[q][1]) E[q] += m; }
      }
      const tot = E.reduce((a, c) => a + c, 0);
      // costura do loop e fim da base
      const seam = Math.abs(L[n - 1] - L[0]);
      let tail = 0; for (let i = n - 2205; i < n; i++) tail += L[i] * L[i];
      const stereo = (() => { let d = 0; for (let i = 0; i < n; i++) d += Math.abs(L[i] - R[i]); return d / n; })();
      return { dur: n / sr, ms: Math.round(ms), peak: pk, rms: Math.sqrt(ss / n), clip, dc: dc / n, silentPct: 100 * silent / n, bands: E.map(e => Math.round(100 * e / tot)), seam, tailRms: Math.sqrt(tail / 2205), lrDiff: stereo };
    }, s);
    out.push([s, r]);
  }
  const bpm = await p.evaluate(() => GNON.svc.styles.map(s => [s, GNON.svc.bpm(s)]));
  console.log('estilo      bpm  dur(s) render(ms) pico   rms    clip  dc      mudo%  graves/médio-b/médios/presença/agudos(%)  costura  cauda  L-R');
  out.forEach(([s, r]) => console.log(s.padEnd(11), String(bpm.find(x => x[0] === s)[1]).padStart(3), r.dur.toFixed(1).padStart(7), String(r.ms).padStart(8), r.peak.toFixed(2).padStart(7), r.rms.toFixed(3).padStart(6), String(r.clip).padStart(5), r.dc.toFixed(4).padStart(8), r.silentPct.toFixed(1).padStart(6), r.bands.join('/').padStart(26), r.seam.toFixed(3).padStart(8), r.tailRms.toFixed(3).padStart(6), r.lrDiff.toFixed(4)));
  await b.close();
})();
