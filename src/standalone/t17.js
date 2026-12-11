const { chromium } = require('playwright'); const fs = require('fs'); const http = require('http'); const path = require('path');
const ok = (c, m) => { console.log((c ? 'PASS ' : 'FAIL ') + m); if (!c) process.exitCode = 1; };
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
  fs.writeFileSync('out/melodia.wav', wav(44100)); fs.writeFileSync('out/nao_e_audio.wav', Buffer.from('isto não é um áudio de verdade'));
  const root = path.join(process.cwd(), 'dist');
  const srv = http.createServer((q, r) => { const f = path.join(root, q.url.split('?')[0] === '/' ? 'index.html' : decodeURIComponent(q.url.split('?')[0])); fs.readFile(f, (e, d) => { if (e) { r.statusCode = 404; r.end(); } else { r.setHeader('content-type', f.endsWith('.js') ? 'text/javascript' : f.endsWith('.json') ? 'application/json' : f.endsWith('.html') ? 'text/html' : 'application/octet-stream'); r.end(d); } }); }).listen(8794);
  const b = await chromium.launch();
  const ctx = await b.newContext({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 1, hasTouch: true, isMobile: true, acceptDownloads: true });
  const p = await ctx.newPage(); const errs = [];
  p.on('console', m => { if (m.type() === 'error') errs.push('console: ' + m.text()); }); p.on('pageerror', e => errs.push('PAGEERROR: ' + e.message));
  await p.goto('http://localhost:8794/index.html'); await p.waitForTimeout(900);
  const body = () => p.locator('#stage').innerText(); const hash = () => p.evaluate(() => location.hash);
  await p.locator('[role=checkbox]').tap(); await p.locator('input[name=name]').fill('Rafa Lima'); await p.locator('input[name=email]').fill('rafa@email.com'); await p.locator('input[name=password]').fill('senha-forte-1');
  await p.locator('button[type=submit]').tap(); await p.waitForTimeout(1200);
  await p.locator('nav a[aria-label="Criar"]').tap(); await p.waitForTimeout(700);
  await p.screenshot({ path: 'shots/70_estudio_card.png' });
  const card = p.getByRole('link', { name: /Levar para o FL Studio/ });
  ok(await card.isVisible(), 'Estúdio mostra o cartão "Levar para o FL Studio"');
  await card.tap(); await p.waitForTimeout(800);
  ok(await hash() === '#/daw', 'cartão abre a tela FL Studio');
  await p.screenshot({ path: 'shots/71_daw_topo.png' });
  ok(/Base instrumental/.test(await body()) && /Áudio para MIDI/.test(await body()) && /Em preparação/.test(await body()), 'tela tem as 3 seções');

  // tom, andamento, estilo
  const first = await body();
  ok(/tom original/.test(first), 'começa no tom original');
  for (let i = 0; i < 3; i++) await p.getByRole('button', { name: 'Tom mais agudo' }).tap();
  await p.waitForTimeout(250);
  ok(/\+3 semitons/.test(await body()), 'Tom mais agudo ×3 mostra +3 semitons');
  await p.getByRole('button', { name: 'Sertanejo', exact: true }).tap(); await p.waitForTimeout(250);
  ok(/tom original/.test(await body()) && /Sol maior/.test(await body()), 'trocar de estilo volta ao tom do estilo (Sertanejo = Sol maior)');
  await p.getByRole('button', { name: 'Tom mais grave' }).tap(); await p.getByRole('button', { name: 'Tom mais grave' }).tap(); await p.waitForTimeout(200);
  ok(/Fá maior/.test(await body()) && /F · -2 semitons/.test(await body()), 'Tom mais grave ×2: Fá maior (F, -2 semitons)');
  await p.evaluate(() => { const e = document.getElementById('dbpm'); e.value = '100'; e.dispatchEvent(new Event('input', { bubbles: true })); }); await p.waitForTimeout(250);
  ok(/100 BPM/.test(await body()), 'slider de andamento muda para 100 BPM');
  await p.getByRole('button', { name: '16 compassos' }).tap(); await p.waitForTimeout(200);
  ok(/Sertanejo · 100 BPM · Fá maior · 16 compassos/.test(await body()), 'resumo da base atualiza');
  await p.getByRole('button', { name: '8 compassos' }).tap(); await p.waitForTimeout(200);

  // pacote ZIP
  const [dl] = await Promise.all([p.waitForEvent('download', { timeout: 60000 }), p.getByRole('button', { name: /Baixar pacote/ }).tap()]);
  ok(dl.suggestedFilename() === 'GNON_Sertanejo_100bpm_F.zip', 'arquivo baixado tem o nome certo (' + dl.suggestedFilename() + ')');
  await dl.saveAs('out/ui_pacote.zip');
  await p.waitForFunction(() => /Pronto:/.test(document.getElementById('stage').innerText), null, { timeout: 30000 });
  ok(/Pronto: GNON_Sertanejo_100bpm_F\.zip/.test(await body()), 'mensagem de pronto aparece');
  ok(fs.statSync('out/ui_pacote.zip').size > 1e6, 'ZIP baixado tem tamanho real (' + Math.round(fs.statSync('out/ui_pacote.zip').size / 1024) + ' KB)');
  await p.screenshot({ path: 'shots/72_daw_zip_pronto.png' });

  // áudio -> MIDI
  await p.evaluate(() => document.getElementById('dmidi').scrollIntoView());
  await p.waitForTimeout(300);
  ok(await p.locator('#gnon-audio').count() === 1, 'campo de áudio existe (endereço http)');
  const t0 = Date.now();
  await p.setInputFiles('#gnon-audio', 'out/nao_e_audio.wav');
  await p.waitForFunction(() => /Não consegui abrir esse áudio|Não consegui converter/.test(document.getElementById('stage').innerText), null, { timeout: 30000 });
  ok(/Não consegui abrir esse áudio/.test(await body()), 'arquivo que não é áudio dá mensagem clara');
  await p.setInputFiles('#gnon-audio', 'out/melodia.wav');
  await p.waitForTimeout(500);
  ok(/Analisando/.test(await body()), 'mostra "Analisando…" com progresso');
  await p.screenshot({ path: 'shots/73_daw_analisando.png' });
  await p.waitForFunction(() => /\d+ notas? em/.test(document.getElementById('stage').innerText), null, { timeout: 120000 });
  console.log('conversão: ' + ((Date.now() - t0) / 1000).toFixed(1) + ' s');
  ok(/5 notas em 4 s, de Dó4 a Lá4/.test(await body()), 'resultado: 5 notas de Dó4 a Lá4');
  ok(!/Não consegui abrir/.test(await body()), 'erro anterior some depois de um áudio válido');
  await p.evaluate(() => { const e = document.getElementById('mbpm'); e.value = '90'; e.dispatchEvent(new Event('input', { bubbles: true })); }); await p.waitForTimeout(200);
  await p.screenshot({ path: 'shots/74_daw_resultado.png' });
  const [dm] = await Promise.all([p.waitForEvent('download', { timeout: 20000 }), p.getByRole('button', { name: /Baixar MIDI/ }).tap()]);
  ok(dm.suggestedFilename() === 'melodia_90bpm.mid', 'MIDI baixado: ' + dm.suggestedFilename());
  await dm.saveAs('out/ui_melodia.mid');
  await p.getByRole('button', { name: 'Vários sons juntos' }).tap(); await p.waitForTimeout(300);
  ok(/\d+ notas? em/.test(await body()), 'alternar "Vários sons juntos" mantém o resultado');
  ok(errs.length === 0, 'sem erros de página' + (errs.length ? ': ' + errs.join(' | ') : ''));

  // aberto como arquivo solto: avisa em vez de quebrar
  const p2 = await (await b.newContext({ viewport: { width: 390, height: 844 }, hasTouch: true, isMobile: true })).newPage(); const e2 = [];
  p2.on('pageerror', e => e2.push(e.message));
  await p2.goto('file://' + process.cwd() + '/dist/index.html'); await p2.waitForTimeout(800);
  await p2.locator('[role=checkbox]').tap(); await p2.locator('input[name=name]').fill('Rafa Lima'); await p2.locator('input[name=email]').fill('rafa@email.com'); await p2.locator('input[name=password]').fill('senha-forte-1');
  await p2.locator('button[type=submit]').tap(); await p2.waitForTimeout(1200);
  await p2.evaluate(() => { location.hash = '#/daw'; }); await p2.waitForTimeout(800);
  const t2 = await p2.locator('#stage').innerText();
  ok(/Este recurso precisa que o app esteja aberto pelo endereço/.test(t2) && await p2.locator('#gnon-audio').count() === 0, 'como arquivo solto, áudio→MIDI avisa o que fazer');
  ok(/Baixar pacote/.test(t2), 'como arquivo solto, o pacote ZIP continua disponível');
  ok(e2.length === 0, 'sem erros de página (arquivo solto)');
  await b.close(); srv.close();
})().catch(e => { console.log('FAIL exceção: ' + e.message.split('\n').slice(0, 3).join(' / ')); process.exit(1); });
