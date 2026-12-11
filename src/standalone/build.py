#!/usr/bin/env python3
"""Empacota as 6 telas (.dc.html) num app único: dist/index.html (+ PWA)."""
import base64, json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.join(HERE, '..', 'real')
DIST = os.path.join(HERE, 'dist')
os.makedirs(DIST, exist_ok=True)

SCREENS = [
    ('entrar', 'Entrar', 'AppEntrar'),
    ('inicio', 'Início', 'AppInicio'),
    ('criar', 'Estúdio', 'AppCriar'),
    ('gravar', 'Cantar', 'AppGravar'),
    ('daw', 'FL Studio', 'AppDaw'),
    ('biblioteca', 'Biblioteca', 'AppBiblioteca'),
    ('feat', 'Enviar em Feat', 'AppFeat'),
    ('perfil', 'Perfil', 'AppPerfil'),
]

def read(p):
    return open(p, encoding='utf-8').read()

FONT_REL = 'node_modules/@fontsource-variable/figtree/files/figtree-latin-wght-normal.woff2'
FONT = next((c for c in [os.path.join(HERE, 'fontpkg', FONT_REL), os.path.join(HERE, '..', FONT_REL)] if os.path.exists(c)), None)
assert FONT, 'fonte não encontrada: rode "npm install" na pasta src'
font_b64 = base64.b64encode(open(FONT, 'rb').read()).decode()

# CSS global (igual em todas as telas): pega do helmet da primeira
first = read(os.path.join(PROJ, SCREENS[0][2] + '.dc.html'))
css = re.search(r'<helmet>.*?<style>(.*?)</style>', first, re.S).group(1)

routes = {s[2] + '.dc.html': '#/' + s[0] for s in SCREENS}

defs = []
for slug, title, base in SCREENS:
    src = read(os.path.join(PROJ, base + '.dc.html'))
    tpl = re.search(r'<x-dc>(.*?)</x-dc>', src, re.S).group(1)
    tpl = re.sub(r'<helmet>.*?</helmet>', '', tpl, flags=re.S)
    tpl = tpl.replace('height:844px', 'height:var(--H)')
    js = re.search(r'data-dc-script[^>]*>(.*?)</script>', src, re.S).group(1)
    assert '844' not in js.replace('0.844', ''), 'dimensão fixa no script de ' + base
    tpl_js = json.dumps(tpl, ensure_ascii=False).replace('</', '<\\/')
    defs.append("GNON.defineScreen(%s, %s, %s, (function (DCLogic) {\n%s\nreturn Component;\n})(GNON.DCLogic));" % (
        json.dumps(slug), json.dumps(title, ensure_ascii=False), tpl_js, js))

runtime = read(os.path.join(HERE, 'runtime.js'))
services = read(os.path.join(HERE, 'services.js'))

html = '''<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="theme-color" content="#0A0A0C">
<meta name="color-scheme" content="dark">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
<meta name="apple-mobile-web-app-title" content="GNON">
<title>GNON PRO MUSIC</title>
<link rel="manifest" href="manifest.webmanifest">
<link rel="apple-touch-icon" href="icon-180.png">
<style>
@font-face{font-family:Figtree;font-style:normal;font-weight:300 900;font-display:swap;src:url(data:font/woff2;base64,%(font)s) format("woff2");unicode-range:U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD}
%(css)s
html,body{margin:0;height:100%%;overflow:hidden;background:#0A0A0C;overscroll-behavior:none}
body{position:fixed;left:0;top:0;right:0;bottom:0;-webkit-user-select:none;user-select:none}
input,textarea{-webkit-user-select:text;user-select:text}
#stage{position:fixed;left:0;top:0;width:390px;transform-origin:0 0;overflow:hidden;background:#0A0A0C;color:#F5F5F7;contain:layout paint}
html[data-frame=desk] body{background:#050507}
html[data-frame=desk] #stage{border-radius:30px;box-shadow:0 0 0 1px rgba(255,255,255,.10),0 40px 120px rgba(0,0,0,.65)}
html[data-nav=again] .dock{animation:none}
html[data-nav=again] .rise{animation-duration:220ms}
</style>
</head>
<body>
<div id="stage" role="application" aria-label="GNON PRO MUSIC"></div>
<noscript>Ative o JavaScript para usar o GNON PRO MUSIC.</noscript>
<script>
%(runtime)s
</script>
<script>
%(services)s
</script>
<script>
GNON.routes(%(routes)s);
%(defs)s
GNON.guard = function (h) { var u = GNON.svc.auth.user(); if (!u) return h === 'entrar' ? null : 'entrar'; return h === 'entrar' ? 'inicio' : null; };
GNON.svc.init().then(function () { GNON.start(); });
if ('serviceWorker' in navigator && /^https?:$/.test(location.protocol)) {
  var hadSW = !!navigator.serviceWorker.controller;
  navigator.serviceWorker.addEventListener('controllerchange', function () {
    if (!hadSW) { hadSW = true; return; }
    // saiu versão nova: recarrega sozinho, mas só se a pessoa não estiver gravando nem editando
    var st = GNON.state, ocupado = (st.rs && st.rs !== 'idle') || st.edit;
    if (!ocupado) location.reload(); else window.addEventListener('hashchange', function () { location.reload(); }, { once: true });
  });
  window.addEventListener('load', function () { navigator.serviceWorker.register('sw.js').catch(function () {}); });
}
</script>
</body>
</html>
''' % dict(font=font_b64, css=css, runtime=runtime, services=services, routes=json.dumps(routes), defs='\n'.join(defs))

open(os.path.join(DIST, 'index.html'), 'w', encoding='utf-8').write(html)
print('index.html', len(html))
