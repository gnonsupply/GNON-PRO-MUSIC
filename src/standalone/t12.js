const { chromium } = require('playwright');
const ok = (c, m) => { console.log((c ? 'PASS ' : 'FAIL ') + m); if (!c) process.exitCode = 1; };
(async () => {
  // sem a flag de autoplay: vale a política real dos navegadores
  const b = await chromium.launch({ args: ['--use-fake-ui-for-media-stream', '--use-fake-device-for-media-stream'] });
  const ctx = await b.newContext({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 1, hasTouch: true, isMobile: true, permissions: ['microphone'] });
  const p = await ctx.newPage();
  const errs = [];
  p.on('console', m => { if (m.type() === 'error') errs.push('console: ' + m.text()); });
  p.on('pageerror', e => errs.push('PAGEERROR: ' + e.message));
  await p.goto('file://' + process.cwd() + '/dist/index.html'); await p.waitForTimeout(800);
  const body = () => p.locator('#stage').innerText();
  const hash = () => p.evaluate(() => location.hash);

  // conta
  await p.locator('[role=checkbox]').tap();
  await p.locator('input[name=name]').fill('Rafa Lima');
  await p.locator('input[name=email]').fill('rafa@email.com');
  await p.locator('input[name=password]').fill('senha-forte-1');
  await p.locator('button[type=submit]').tap(); await p.waitForTimeout(1200);
  ok(await hash() === '#/inicio', 'conta criada');

  // abrir a edição
  await p.locator('nav a[aria-label="Perfil"]').tap(); await p.waitForTimeout(700);
  ok(/Adicione uma bio/.test(await body()), 'bio vazia mostra convite para escrever');
  ok(/GNON PRO MUSIC · v4/.test(await body()), 'versão v4 aparece no Perfil');
  await p.getByRole('button', { name: 'Editar perfil', exact: true }).tap(); await p.waitForTimeout(700);
  const dlg = p.getByRole('dialog', { name: 'Editar perfil' });
  ok(await dlg.isVisible(), 'folha "Editar perfil" abre');
  ok(await p.locator('input[name=ename]').inputValue() === 'Rafa Lima', 'campo Nome vem preenchido');
  ok(await p.locator('input[name=ehandle]').inputValue() === 'rafalima', 'campo @usuário vem preenchido');
  await p.screenshot({ path: 'shots/60_editar_vazio.png' });

  // validações
  await p.locator('input[name=ehandle]').fill('ab');
  await p.getByRole('button', { name: 'Salvar alterações' }).tap(); await p.waitForTimeout(250);
  ok(/de 3 a 20 caracteres/.test(await dlg.innerText()), 'valida @usuário curto');
  await p.locator('input[name=ehandle]').fill('gnonpromusic');
  await p.getByRole('button', { name: 'Salvar alterações' }).tap(); await p.waitForTimeout(250);
  ok(/reservado/.test(await dlg.innerText()), 'bloqueia @usuário reservado');
  await p.locator('input[name=ename]').fill('');
  await p.locator('input[name=ehandle]').fill('rafalima');
  await p.getByRole('button', { name: 'Salvar alterações' }).tap(); await p.waitForTimeout(250);
  ok(/Informe seu nome/.test(await dlg.innerText()), 'valida nome vazio');
  // letras inválidas são limpas na digitação
  await p.locator('input[name=ehandle]').fill('');
  await p.locator('input[name=ehandle]').pressSequentially('Rafa.Lima #01!', { delay: 10 });
  ok(await p.locator('input[name=ehandle]').inputValue() === 'rafa.lima01', '@usuário limpa maiúsculas e símbolos (' + await p.locator('input[name=ehandle]').inputValue() + ')');

  // preencher de verdade + foto
  await p.locator('input[name=ename]').fill('Rafael Lima');
  await p.locator('textarea[name=ebio]').fill('Cantando as minhas letras, com a minha voz.');
  ok(/43\/120|4\d\/120/.test(await dlg.innerText()), 'contador da bio atualiza');
  await p.locator('#gnon-photo').setInputFiles('foto-teste.jpg'); await p.waitForTimeout(700);
  ok(await dlg.locator('img').count() === 1, 'prévia da foto aparece na folha');
  ok(/Trocar foto/.test(await dlg.innerText()) && /Remover foto/.test(await dlg.innerText()), 'botões Trocar/Remover foto');
  await p.screenshot({ path: 'shots/61_editar_preenchido.png' });
  await p.getByRole('button', { name: 'Salvar alterações' }).tap(); await p.waitForTimeout(800);
  ok(await dlg.count() === 0, 'folha fecha depois de salvar');

  let t = await body();
  ok(/Rafael Lima/.test(t) && /@rafa\.lima01/.test(t) && /Cantando as minhas letras/.test(t), 'Perfil mostra nome, @usuário e bio novos');
  const av = await p.locator('#stage img[src^="data:image/jpeg"]').count();
  ok(av >= 1, 'foto aparece no avatar do Perfil');
  const size = await p.evaluate(() => { const u = JSON.parse(localStorage.getItem('gnon.users')); const r = Object.values(u)[0]; return { n: r.photo.length, h: r.handle, b: r.bio }; });
  ok(size.n > 2000 && size.n < 120000, 'foto guardada é pequena (' + Math.round(size.n / 1024) + ' KB)');
  const dim = await p.evaluate(() => new Promise((res) => { const i = new Image(); i.onload = () => res([i.naturalWidth, i.naturalHeight]); i.src = Object.values(JSON.parse(localStorage.getItem('gnon.users')))[0].photo; }));
  ok(dim[0] === 320 && dim[1] === 320, 'foto recortada em quadrado 320x320 (' + dim + ')');
  await p.screenshot({ path: 'shots/62_perfil_editado.png' });

  // Início mostra a foto
  await p.locator('nav a[aria-label="Início"]').tap(); await p.waitForTimeout(700);
  ok(await p.locator('a[aria-label="Seu perfil"] img').count() === 1, 'avatar do Início mostra a foto');
  await p.screenshot({ path: 'shots/63_inicio_foto.png' });

  // persiste após recarregar
  await p.reload(); await p.waitForTimeout(900);
  await p.locator('nav a[aria-label="Perfil"]').tap(); await p.waitForTimeout(600);
  t = await body();
  ok(/Rafael Lima/.test(t) && await p.locator('#stage img[src^="data:image/jpeg"]').count() >= 1, 'perfil e foto continuam depois de recarregar');

  // cancelar não altera; Esc fecha; remover foto
  await p.getByRole('button', { name: 'Editar perfil', exact: true }).tap(); await p.waitForTimeout(600);
  await p.locator('input[name=ename]').fill('Outro Nome');
  await p.getByRole('button', { name: 'Cancelar' }).tap(); await p.waitForTimeout(600);
  ok(!/Outro Nome/.test(await body()) && /Rafael Lima/.test(await body()), 'Cancelar descarta as mudanças');
  await p.getByRole('button', { name: 'Editar perfil', exact: true }).tap(); await p.waitForTimeout(600);
  await p.keyboard.press('Escape'); await p.waitForTimeout(600);
  ok(await p.getByRole('dialog', { name: 'Editar perfil' }).count() === 0, 'Esc fecha a folha');
  await p.getByRole('button', { name: 'Editar perfil', exact: true }).tap(); await p.waitForTimeout(600);
  await p.getByRole('button', { name: 'Remover foto' }).tap(); await p.waitForTimeout(200);
  await p.getByRole('button', { name: 'Salvar alterações' }).tap(); await p.waitForTimeout(700);
  ok(await p.locator('#stage img[src^="data:image/jpeg"]').count() === 0, 'remover foto volta às iniciais');
  ok(/RL/.test(await body()), 'iniciais RL de volta');

  // arquivo que não é imagem
  await p.getByRole('button', { name: 'Editar perfil', exact: true }).tap(); await p.waitForTimeout(600);
  await p.locator('#gnon-photo').setInputFiles({ name: 'a.txt', mimeType: 'text/plain', buffer: Buffer.from('oi') }); await p.waitForTimeout(500);
  ok(/Não consegui abrir essa imagem/.test(await p.getByRole('dialog').innerText()), 'arquivo que não é imagem dá erro claro');
  await p.keyboard.press('Escape'); await p.waitForTimeout(500);

  // @usuário já usado por outra conta
  await p.getByRole('button', { name: 'Sair da conta' }).tap(); await p.waitForTimeout(700);
  await p.getByRole('button', { name: 'Criar conta', exact: true }).first().tap(); await p.waitForTimeout(200);
  await p.locator('[role=checkbox]').tap();
  await p.locator('input[name=name]').fill('Bia Souza');
  await p.locator('input[name=email]').fill('bia@email.com');
  await p.locator('input[name=password]').fill('outra-senha-1');
  await p.locator('button[type=submit]').tap(); await p.waitForTimeout(1200);
  await p.locator('nav a[aria-label="Perfil"]').tap(); await p.waitForTimeout(600);
  await p.getByRole('button', { name: 'Editar perfil', exact: true }).tap(); await p.waitForTimeout(600);
  await p.locator('input[name=ehandle]').fill('rafa.lima01');
  await p.getByRole('button', { name: 'Salvar alterações' }).tap(); await p.waitForTimeout(300);
  ok(/já está em uso/.test(await p.getByRole('dialog').innerText()), '@usuário de outra conta é recusado');
  await p.keyboard.press('Escape'); await p.waitForTimeout(500);

  // player: aleatório / repetir / cantar junto
  await p.locator('nav a[aria-label="Início"]').tap(); await p.waitForTimeout(800);
  await p.locator('section[aria-label="Tocadas recentemente"] button').first().tap(); await p.waitForTimeout(500);
  await p.getByRole('button', { name: 'Abrir Tocando agora' }).tap(); await p.waitForTimeout(700);
  const shuf = p.getByRole('button', { name: 'Aleatório' }), rep = p.getByRole('button', { name: 'Repetir faixa' });
  ok(await shuf.getAttribute('aria-pressed') === 'false', 'Aleatório começa desligado');
  await shuf.tap(); await p.waitForTimeout(200);
  ok(await shuf.getAttribute('aria-pressed') === 'true', 'Aleatório liga');
  await rep.tap(); await p.waitForTimeout(200);
  ok(await rep.getAttribute('aria-pressed') === 'true', 'Repetir liga');
  await p.screenshot({ path: 'shots/64_player_controles.png' });
  const cur0 = await p.evaluate(() => GNON.state.cur);
  const seen = new Set();
  for (let i = 0; i < 6; i++) { await p.getByRole('button', { name: 'Próxima faixa' }).tap(); await p.waitForTimeout(120); seen.add(await p.evaluate(() => GNON.state.cur)); }
  ok(seen.size >= 3 && !seen.has(undefined), 'com Aleatório, "próxima" pula para faixas variadas (' + [...seen] + ')');
  await shuf.tap(); await p.waitForTimeout(150);
  await p.getByRole('button', { name: /Cantar junto/ }).tap(); await p.waitForTimeout(800);
  ok(await hash() === '#/gravar', 'Cantar junto abre a tela de gravação');
  const pill = await p.locator('#stage span').filter({ hasText: /BPM/ }).first().innerText();
  ok(/BPM/.test(pill), 'gravação já vem no estilo da faixa (' + pill + ')');
  ok(await p.evaluate(() => !GNON.state.playing), 'o player pausa ao ir cantar');

  ok(errs.length === 0, 'sem erros no console' + (errs.length ? ' → ' + errs.slice(0, 3).join(' | ') : ''));
  await b.close();
})().catch(e => { console.log('FAIL exceção: ' + e.message.split('\n')[0]); process.exit(1); });
