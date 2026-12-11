const { chromium } = require('playwright'); const fs = require('fs');
(async () => {
  const b = await chromium.launch(); const p = await (await b.newContext()).newPage();
  const errs = []; p.on('pageerror', e => errs.push(e.message));
  await p.goto('file://' + process.cwd() + '/dist/index.html'); await p.waitForTimeout(700);
  for (const [style, o] of [['Trap', { bpm: 150, tr: 3, bars: 4 }], ['Sertanejo', {}], ['Gospel', { tr: -2, bars: 8 }], ['Rock', {}], ['Funk', {}]]) {
    const r = await p.evaluate(async ([s, o]) => {
      const midi = btoa(String.fromCharCode.apply(null, GNON.svc.midiFromPattern(s, o)));
      const x = await GNON.svc.exportDaw(s, o);
      const zip = await new Promise((res) => { const fr = new FileReader(); fr.onload = () => res(fr.result.split(',')[1]); fr.readAsDataURL(x.blob); });
      return { midi, zip, name: x.name, files: x.files, key: GNON.svc.keyName(s, o.tr || 0) };
    }, [style, o]);
    fs.writeFileSync('out/' + style + '.mid', Buffer.from(r.midi, 'base64')); fs.writeFileSync('out/' + r.name, Buffer.from(r.zip, 'base64'));
    console.log(style, r.name, JSON.stringify(r.key), r.files.join(','));
  }
  console.log(errs.join('|') || 'sem erros de página');
  await b.close();
})();
