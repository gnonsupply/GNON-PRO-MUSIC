const { chromium } = require('playwright');
const ok = (c, m) => console.log((c ? 'PASS ' : 'FAIL ') + m);
(async () => {
  const b = await chromium.launch({ args: ['--use-fake-ui-for-media-stream', '--use-fake-device-for-media-stream', '--autoplay-policy=no-user-gesture-required'] });
  const ctx = await b.newContext({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 1, hasTouch: true, isMobile: true, permissions: ['microphone'] });
  const p = await ctx.newPage();
  const errs = [];
  p.on('console', m => { if (m.type() === 'error' || m.type() === 'warning') errs.push(m.type() + ': ' + m.text()); });
  p.on('pageerror', e => errs.push('PAGEERROR: ' + e.message));
  const url = 'file://' + process.cwd() + '/dist/index.html';
  await p.goto(url); await p.waitForTimeout(900);
  const hash = () => p.evaluate(() => location.hash);
  const body = () => p.locator('#stage').innerText();
  ok(await p.getByRole('button', { name: 'Criar conta', exact: true }).count() > 0, 'sem conta → tela Entrar');

  // validações
  await p.getByRole('button', { name: 'Criar conta', exact: true }).last().tap(); await p.waitForTimeout(200);
  ok(/Marque a autoriza/.test(await body()), 'pede a autorização antes de criar');
  await p.locator('[role=checkbox]').tap(); await p.waitForTimeout(150);
  await p.locator('button[type=submit]').tap(); await p.waitForTimeout(300);
  ok(/Informe seu nome/.test(await body()), 'valida nome');
  await p.locator('input[name=name]').fill('Rafa Lima');
  await p.locator('input[name=email]').fill('rafa');
  await p.locator('button[type=submit]').tap(); await p.waitForTimeout(300);
  ok(/e-mail válido/.test(await body()), 'valida e-mail');
  await p.locator('input[name=email]').fill('rafa@email.com');
  await p.locator('input[name=password]').fill('123');
  await p.locator('button[type=submit]').tap(); await p.waitForTimeout(300);
  ok(/pelo menos 8/.test(await body()), 'valida senha');
  await p.locator('input[name=password]').fill('senha-forte-1');
  await p.locator('button[type=submit]').tap(); await p.waitForTimeout(1200);
  ok(await hash() === '#/inicio', 'conta criada → Início (' + await hash() + ')');
  ok(/RL/.test(await body()), 'avatar com as iniciais da pessoa');
  await p.screenshot({ path: 'shots/50_inicio_real.png' });

  // Perfil
  await p.locator('nav a[aria-label="Perfil"]').tap(); await p.waitForTimeout(700);
  let t = await body();
  ok(/@rafalima/.test(t) && /Rafa Lima/.test(t), 'Perfil mostra @rafalima e Rafa Lima');
  ok(/Nenhuma faixa pública/.test(t), 'Perfil sem faixas públicas ainda');
  await p.screenshot({ path: 'shots/51_perfil_real.png' });
  // Biblioteca vazia
  await p.locator('nav a[aria-label="Biblioteca"]').tap(); await p.waitForTimeout(700);
  ok(/Sua biblioteca está vazia/.test(await body()), 'Biblioteca vazia no começo');

  // Estúdio → Cantar
  await p.locator('nav a[aria-label="Criar"]').tap(); await p.waitForTimeout(600);
  await p.getByRole('link', { name: /Cantar e gerar música/ }).tap(); await p.waitForTimeout(700);
  ok(await hash() === '#/gravar', 'Cantar e gerar → tela de gravação');
  await p.screenshot({ path: 'shots/52_gravar_idle.png' });
  await p.getByRole('button', { name: 'Começar a cantar' }).tap();
  await p.waitForTimeout(1200);
  ok(/^[1-4]$/m.test(await p.locator('.mono').first().innerText()), 'contagem regressiva aparece');
  await p.screenshot({ path: 'shots/53_gravar_count.png' });
  await p.getByRole('button', { name: 'Terminar gravação' }).waitFor({ timeout: 8000 });
  ok(true, 'entrou em gravação');
  await p.waitForTimeout(5000);
  await p.screenshot({ path: 'shots/54_gravar_rec.png' });
  await p.getByRole('button', { name: 'Terminar gravação' }).tap();
  await p.waitForTimeout(400);
  await p.screenshot({ path: 'shots/55_gravar_proc.png' });
  await p.waitForFunction(() => location.hash === '#/biblioteca', null, { timeout: 20000 });
  await p.waitForTimeout(800);
  t = await body();
  ok(/NOVA/.test(t) && /Acordei com a cidade/.test(t), 'faixa criada aparece na Biblioteca com NOVA');
  ok(/Faixa criada/.test(t), 'aviso "Faixa criada"');
  await p.screenshot({ path: 'shots/56_biblioteca_nova.png' });

  // analisar o áudio gerado
  const info = await p.evaluate(async () => {
    const tr = GNON.svc.userTracks()[0];
    const ab = await tr.audio.arrayBuffer();
    const ac = new (window.AudioContext || window.webkitAudioContext)();
    const buf = await ac.decodeAudioData(ab.slice(0));
    const d = buf.getChannelData(0); let pk = 0, s = 0, silent = 0;
    for (let i = 0; i < d.length; i++) { const a = Math.abs(d[i]); if (a > pk) pk = a; s += d[i] * d[i]; if (a < 0.002) silent++; }
    return { size: tr.audio.size, dur: buf.duration, rate: buf.sampleRate, ch: buf.numberOfChannels, peak: pk, rms: Math.sqrt(s / d.length), silentPct: silent / d.length, style: tr.style, title: tr.title };
  });
  console.log('faixa:', JSON.stringify(info));
  ok(info.dur > 6 && info.peak > 0.5 && info.peak <= 1 && info.rms > 0.03 && info.silentPct < 0.5, 'áudio gerado tem conteúdo, sem estourar');

  // tocar de verdade
  await p.getByRole('button', { name: /Acordei com a cidade/ }).first().tap(); await p.waitForTimeout(2200);
  const tm = await p.evaluate(() => ({ t: GNON.svc.audio.time(), playing: GNON.state.playing }));
  ok(tm.playing && tm.t > 1, 'player toca o áudio real (t=' + tm.t.toFixed(2) + 's)');
  // publicar
  await p.getByRole('button', { name: 'Publicar no perfil' }).first().tap(); await p.waitForTimeout(400);
  ok(/Pública/.test(await body()), 'publicar muda para Pública');
  await p.locator('nav a[aria-label="Perfil"]').tap(); await p.waitForTimeout(700);
  ok(/Acordei com a cidade/.test(await body()), 'faixa pública aparece no Perfil');
  await p.screenshot({ path: 'shots/57_perfil_pub.png' });

  // demo toca instrumental
  await p.locator('nav a[aria-label="Início"]').tap(); await p.waitForTimeout(600);
  await p.locator('button', { hasText: 'Madrugada' }).first().tap(); await p.waitForTimeout(2500);
  const dm = await p.evaluate(() => ({ t: GNON.svc.audio.time(), playing: GNON.state.playing }));
  ok(dm.playing && dm.t > 0.5, 'faixa de exemplo toca uma base (t=' + dm.t.toFixed(2) + 's)');

  // persistência: recarrega, sessão continua e faixa continua lá
  await p.reload(); await p.waitForTimeout(1200);
  ok(await hash() === '#/inicio', 'após recarregar continua logado');
  await p.locator('nav a[aria-label="Biblioteca"]').tap(); await p.waitForTimeout(700);
  ok(/Acordei com a cidade/.test(await body()) && /Pública/.test(await body()), 'faixa e status salvos após recarregar');

  // logout e login com senha errada / certa
  await p.locator('nav a[aria-label="Perfil"]').tap(); await p.waitForTimeout(600);
  await p.getByRole('button', { name: 'Sair da conta' }).tap(); await p.waitForTimeout(800);
  ok(await hash() === '#/entrar', 'sair leva à tela Entrar');
  await p.getByRole('button', { name: 'Entrar', exact: true }).tap(); await p.waitForTimeout(300);
  await p.locator('input[name=email]').fill('rafa@email.com');
  await p.locator('input[name=password]').fill('errada-123');
  await p.locator('button[type=submit]').tap(); await p.waitForTimeout(800);
  ok(/incorretos/.test(await body()), 'senha errada mostra erro');
  await p.locator('input[name=password]').fill('senha-forte-1');
  await p.locator('button[type=submit]').tap(); await p.waitForTimeout(1200);
  ok(await hash() === '#/inicio', 'login correto entra no app');
  // apagar faixa
  await p.locator('nav a[aria-label="Biblioteca"]').tap(); await p.waitForTimeout(700);
  await p.getByRole('button', { name: /^Apagar Acordei/ }).tap(); await p.waitForTimeout(250);
  await p.getByRole('button', { name: 'Apagar', exact: true }).tap(); await p.waitForTimeout(500);
  ok(/Sua biblioteca está vazia/.test(await body()), 'apagar faixa funciona');
  console.log(errs.join('\n') || 'no console errors');
  await b.close();
})();
