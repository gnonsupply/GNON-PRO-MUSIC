const { chromium } = require('playwright');
const ok = (c, m) => { console.log((c ? 'PASS ' : 'FAIL ') + m); if (!c) process.exitCode = 1; };
const fs = require('fs');
if (!fs.existsSync('silencio.wav')) { // 30 s de silêncio, 48 kHz mono 16 bits
  const n = 48000 * 30, h = Buffer.alloc(44); h.write('RIFF', 0); h.writeUInt32LE(36 + n * 2, 4); h.write('WAVEfmt ', 8); h.writeUInt32LE(16, 16); h.writeUInt16LE(1, 20); h.writeUInt16LE(1, 22);
  h.writeUInt32LE(48000, 24); h.writeUInt32LE(96000, 28); h.writeUInt16LE(2, 32); h.writeUInt16LE(16, 34); h.write('data', 36); h.writeUInt32LE(n * 2, 40);
  fs.writeFileSync('silencio.wav', Buffer.concat([h, Buffer.alloc(n * 2)]));
}
const URL = 'file://' + process.cwd() + '/dist/index.html';
async function novo(args, init) {
  const b = await chromium.launch({ args });
  const ctx = await b.newContext({ viewport: { width: 390, height: 844 }, hasTouch: true, isMobile: true, permissions: ['microphone'] });
  if (init) await ctx.addInitScript(init);
  const p = await ctx.newPage();
  p.errs = []; p.on('pageerror', e => p.errs.push(e.message));
  await p.goto(URL); await p.waitForTimeout(700);
  await p.locator('[role=checkbox]').tap();
  await p.locator('input[name=name]').fill('Rafa Lima');
  await p.locator('input[name=email]').fill('rafa@email.com');
  await p.locator('input[name=password]').fill('senha-forte-1');
  await p.locator('button[type=submit]').tap(); await p.waitForTimeout(1000);
  await p.evaluate(() => { location.hash = '#/gravar'; }); await p.waitForTimeout(700);
  return { b, p };
}
const hint = (p) => p.locator('p[role=status]').innerText();
(async () => {
  const FAKE = ['--use-fake-ui-for-media-stream', '--use-fake-device-for-media-stream'];

  // A) microfone mudo → mensagem clara, nada é salvo
  { const { b, p } = await novo([...FAKE, '--use-file-for-fake-audio-capture=' + process.cwd() + '/silencio.wav']);
    await p.getByRole('button', { name: 'Começar a cantar' }).tap();
    await p.getByRole('button', { name: 'Terminar gravação' }).waitFor({ timeout: 9000 });
    await p.waitForTimeout(4500);
    ok(/ouvindo pouco som/.test(await hint(p)), 'mic mudo: aviso "ouvindo pouco som" durante a gravação');
    await p.getByRole('button', { name: 'Terminar gravação' }).tap(); await p.waitForTimeout(800);
    const h = await hint(p);
    ok(/Não captei a sua voz/.test(h), 'mic mudo: erro claro ao terminar (' + h.slice(0, 50) + ')');
    ok(await p.evaluate(() => location.hash) === '#/gravar', 'mic mudo: não cria faixa vazia');
    await p.screenshot({ path: 'shots/70_mic_mudo.png' });
    await b.close(); }

  // B) política real de autoplay (sem a flag) + gravação normal
  { const { b, p } = await novo(FAKE);
    await p.getByRole('button', { name: 'Começar a cantar' }).tap();
    await p.waitForTimeout(400);
    ok(/Permita|Prepare/.test(await hint(p)), 'durante o pedido/contagem mostra o que está acontecendo (' + (await hint(p)).slice(0, 40) + ')');
    await p.getByRole('button', { name: 'Terminar gravação' }).waitFor({ timeout: 9000 });
    await p.waitForTimeout(4200);
    const secs = await p.evaluate(() => GNON.svc.engine.secs());
    ok(secs > 3.5, 'política padrão de autoplay: áudio gravando (' + secs.toFixed(1) + ' s capturados)');
    await p.getByRole('button', { name: 'Terminar gravação' }).tap();
    await p.waitForFunction(() => location.hash === '#/biblioteca', null, { timeout: 20000 });
    ok(/NOVA/.test(await p.locator('#stage').innerText()), 'faixa criada e marcada como NOVA');
    ok(p.errs.length === 0, 'sem erros de página');
    await b.close(); }

  // C) sem trilha de áudio
  { const { b, p } = await novo(FAKE, () => { navigator.mediaDevices.getUserMedia = () => Promise.resolve(new MediaStream()); });
    await p.getByRole('button', { name: 'Começar a cantar' }).tap(); await p.waitForTimeout(900);
    ok(/Não encontrei um microfone/.test(await hint(p)), 'sem microfone: mensagem clara');
    ok(await p.getByRole('button', { name: 'Começar a cantar' }).count() === 1, 'dá para tentar de novo');
    await b.close(); }

  // D) áudio do navegador travado (resume nunca resolve)
  { const { b, p } = await novo(FAKE, () => {
      const Base = window.AudioContext;
      window.AudioContext = class extends Base { get state() { return 'suspended'; } resume() { return new Promise(() => {}); } };
    });
    await p.getByRole('button', { name: 'Começar a cantar' }).tap(); await p.waitForTimeout(3600);
    ok(/bloqueou o áudio/.test(await hint(p)), 'áudio travado: não fica preso, avisa o que fazer (' + (await hint(p)).slice(0, 40) + ')');
    const live = await p.evaluate(() => navigator.mediaDevices.getUserMedia ? 'ok' : 'x');
    await b.close(); }

  // E) permissão negada
  { const { b, p } = await novo(FAKE, () => { navigator.mediaDevices.getUserMedia = () => Promise.reject(Object.assign(new Error('x'), { name: 'NotAllowedError' })); });
    await p.getByRole('button', { name: 'Começar a cantar' }).tap(); await p.waitForTimeout(700);
    ok(/bloqueado/.test(await hint(p)), 'permissão negada: mensagem com o caminho para liberar'); await b.close(); }
})().catch(e => { console.log('FAIL exceção: ' + e.message.split('\n')[0]); process.exit(1); });
