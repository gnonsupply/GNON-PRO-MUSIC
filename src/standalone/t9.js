const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch();   // sem microfone falso: testa o erro
  const ctx = await b.newContext({ viewport: { width: 390, height: 844 }, hasTouch: true, isMobile: true });
  const p = await ctx.newPage();
  const errs = []; p.on('pageerror', e => errs.push(e.message));
  await p.goto('file://' + process.cwd() + '/dist/index.html'); await p.waitForTimeout(900);
  await p.screenshot({ path: 'shots/60_entrar_up.png' });
  await p.getByRole('button', { name: 'Entrar', exact: true }).tap(); await p.waitForTimeout(500);
  await p.screenshot({ path: 'shots/61_entrar_in.png' });
  await p.getByRole('button', { name: 'Criar conta', exact: true }).last().tap(); await p.waitForTimeout(300);
  await p.locator('[role=checkbox]').tap();
  await p.locator('input[name=name]').fill('Ana Souza'); await p.locator('input[name=email]').fill('ana@x.com'); await p.locator('input[name=password]').fill('12345678');
  await p.locator('button[type=submit]').tap(); await p.waitForTimeout(1200);
  await p.evaluate(() => { location.hash = '#/gravar'; }); await p.waitForTimeout(600);
  await p.getByRole('button', { name: 'Começar a cantar' }).tap(); await p.waitForTimeout(1500);
  console.log('hint:', await p.locator('p[role=status]').last().innerText().catch(() => '?'));
  await p.screenshot({ path: 'shots/62_gravar_err.png' });
  console.log(errs.join('|') || 'no page errors');
  await b.close();
})();
