const { chromium } = require('playwright'); const fs = require('fs'); const http = require('http'); const path = require('path');
const ok = (c, m) => { console.log((c ? 'PASS ' : 'FAIL ') + m); if (!c) process.exitCode = 1; };
// melodia de teste: Dó4 Mi4 Sol4 Lá4 Sol4, com harmônicos e leve vibrato, como uma voz
function wav(sr) {
  const notes = [[60, 0.0, 0.55], [64, 0.7, 1.25], [67, 1.4, 1.95], [69, 2.1, 2.65], [67, 2.8, 3.5]];
  const n = Math.floor(sr * 4), x = new Float32Array(n);
  for (const [m, a, b] of notes) { const f = 440 * Math.pow(2, (m - 69) / 12); let ph = 0;
    for (let i = Math.floor(a * sr); i < Math.floor(b * sr); i++) { const t = i / sr, vib = 1 + 0.006 * Math.sin(2 * Math.PI * 5.5 * t); ph += 2 * Math.PI * f * vib / sr;
      const env = Math.min(1, (t - a) / 0.03, (b - t) / 0.05); x[i] += env * (0.5 * Math.sin(ph) + 0.25 * Math.sin(2 * ph) + 0.12 * Math.sin(3 * ph)); } }
  const buf = Buffer.alloc(44 + n * 2); buf.write('RIFF', 0); buf.writeUInt32LE(36 + n * 2, 4); buf.write('WAVEfmt ', 8); buf.writeUInt32LE(16, 16); buf.writeUInt16LE(1, 20); buf.writeUInt16LE(1, 22);
  buf.writeUInt32LE(sr, 24); buf.writeUInt32LE(sr * 2, 28); buf.writeUInt16LE(2, 32); buf.writeUInt16LE(16, 34); buf.write('data', 36); buf.writeUInt32LE(n * 2, 40);
  for (let i = 0; i < n; i++) buf.writeInt16LE(Math.max(-1, Math.min(1, x[i])) * 30000, 44 + i * 2);
  return buf;
}
(async () => {
  const root = path.join(process.cwd(), 'dist');
  const srv = http.createServer((q, r) => { const f = path.join(root, q.url.split('?')[0] === '/' ? 'index.html' : decodeURIComponent(q.url.split('?')[0])); fs.readFile(f, (e, d) => { if (e) { r.statusCode = 404; r.end(); } else { r.setHeader('content-type', f.endsWith('.js') ? 'text/javascript' : f.endsWith('.json') ? 'application/json' : f.endsWith('.html') ? 'text/html' : 'application/octet-stream'); r.end(d); } }); }).listen(8793);
  const b = await chromium.launch(); const p = await (await b.newContext()).newPage();
  const errs = []; p.on('pageerror', e => errs.push(e.message));
  await p.goto('http://localhost:8793/index.html'); await p.waitForTimeout(800);
  ok(await p.evaluate(() => GNON.svc.canAudioToMidi), 'audio para MIDI disponível em endereço http(s)');
  const data = wav(44100).toString('base64');
  const t0 = Date.now();
  const r = await p.evaluate(async (d) => {
    const bytes = Uint8Array.from(atob(d), c => c.charCodeAt(0));
    let pct = 0;
    const out = await GNON.svc.audioToMidi(new File([bytes], 'melodia.wav', { type: 'audio/wav' }), { mono: true, bpm: 100 }, (x) => { pct = x; });
    return { notes: out.notes.map(n => [n.p, +n.t.toFixed(2), +n.d.toFixed(2), +n.a.toFixed(2)]), midi: btoa(String.fromCharCode.apply(null, out.midi)), seconds: out.seconds, pct };
  }, data);
  console.log('tempo de processamento:', ((Date.now() - t0) / 1000).toFixed(1) + 's', '| notas:', JSON.stringify(r.notes));
  const pitches = r.notes.map(n => n[0]);
  ok(JSON.stringify(pitches) === JSON.stringify([60, 64, 67, 69, 67]), 'notas certas: Dó4 Mi4 Sol4 Lá4 Sol4 (' + pitches + ')');
  const starts = r.notes.map(n => n[1]);
  ok([0, 0.7, 1.4, 2.1, 2.8].every((s, i) => Math.abs(starts[i] - s) < 0.12), 'inícios das notas batem com o áudio (' + starts + ')');
  ok(r.pct >= 0.99, 'barra de progresso chegou ao fim (' + r.pct + ')');
  fs.writeFileSync('out/melodia.mid', Buffer.from(r.midi, 'base64'));
  ok(errs.length === 0, 'sem erros de página' + (errs.length ? ': ' + errs[0] : ''));
  await b.close(); srv.close();
})().catch(e => { console.log('FAIL exceção: ' + e.message.split('\n')[0]); process.exit(1); });
