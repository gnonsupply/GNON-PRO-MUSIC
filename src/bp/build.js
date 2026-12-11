// Gera ../../lib/basic-pitch.js e copia o modelo para ../../lib/model/
const esbuild = require('esbuild'); const fs = require('fs'); const path = require('path');
const out = path.join(__dirname, '..', '..', 'lib');
fs.mkdirSync(path.join(out, 'model'), { recursive: true });
esbuild.buildSync({ entryPoints: [path.join(__dirname, 'entry.js')], bundle: true, minify: true, format: 'iife', platform: 'browser', target: 'es2019', outfile: path.join(out, 'basic-pitch.js'), logLevel: 'info' });
const mdir = path.join(__dirname, 'node_modules', '@spotify', 'basic-pitch', 'model');
for (const f of ['model.json', 'group1-shard1of1.bin']) fs.copyFileSync(path.join(mdir, f), path.join(out, 'model', f));
fs.copyFileSync(path.join(__dirname, 'node_modules', '@spotify', 'basic-pitch', 'LICENSE'), path.join(out, 'LICENSE-basic-pitch.txt'));
console.log('ok: lib/basic-pitch.js + lib/model/');
