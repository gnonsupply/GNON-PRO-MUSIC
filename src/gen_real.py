#!/usr/bin/env python3
"""GNON PRO MUSIC — telas do app de verdade (conta, gravação, mixagem, biblioteca real).
Reusa gen_app.py; escreve em real/*.html (usado por standalone/build.py)."""
import os, re
import gen, gen_app
from gen_app import (page, heading, chip_row, dock_fade, svg_line, svg_fill, cover, EXTRA_ENTRAR)

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'real')
os.makedirs(OUT, exist_ok=True)

LY0 = 'Acordei com a cidade cantando\\nCada esquina virou refrão\\nSe a noite é nossa, eu tô chegando\\nCom a minha voz na contramão'

# ------------------------------------------------------------------ player: áudio de verdade
TRACKS_REAL = gen_app.TRACKS.replace('const TR = [', 'const TR0 = [', 1) + '''
    const SVC = (typeof GNON !== 'undefined' && GNON.svc) ? GNON.svc : null;
    const TR = SVC ? SVC.allTracks(TR0) : TR0;
    const NT = TR.length;'''

def base_js_real():
    js = _orig_base_js()
    assert gen_app.TRACKS in js
    js = js.replace(gen_app.TRACKS, TRACKS_REAL)
    js = js.replace('S.ms === undefined ? 64000 :', 'S.ms === undefined ? 0 :')
    assert '64000' not in js
    for a, b in [
        ("((S.cur || 0) + 1) % 9", "((S.cur || 0) + 1) % (this._nt || 9)"),
        ("cur: (cur + 8) % 9", "cur: (cur + NT - 1) % NT"),
        ("cur: (cur + 1) % 9", "cur: (cur + 1) % NT"),
        ("this._dur = TR[cur].d;", "this._dur = TR[cur].d;\n    this._real = !!TR[cur].uid; this._nt = NT;\n    if (SVC) SVC.audio.sync(TR[cur].audio || ('demo:' + TR[cur].g), !!(this.state && this.state.playing));"),
        ("      if (!S.playing) return;\n      const ms =", "      if (!S.playing) return;\n      if (this._real && window.GNON && GNON.svc) {\n        const A = GNON.svc.audio;\n        if (A.ended()) { this.setState({ cur: ((S.cur || 0) + 1) % (this._nt || 9), ms: 0 }); return; }\n        this.setState({ ms: Math.floor(A.time() * 1000) }); return;\n      }\n      const ms ="),
        ("if (this._gt) clearTimeout(this._gt);", "if (this._gt) clearTimeout(this._gt);\n    if (this._lv) clearInterval(this._lv);\n    if (this._ek) window.removeEventListener('keydown', this._ek);\n    if (window.GNON && GNON.svc) GNON.svc.engine.cancel();"),
        # repetir faixa: no demo o relógio simulado volta ao zero; nas faixas reais o <audio> fica em loop
        ("if (ms >= (this._dur || 168) * 1000) { this.setState({ cur: ((S.cur || 0) + 1) % (this._nt || 9), ms: 0 }); return; }",
         "if (ms >= (this._dur || 168) * 1000) { this.setState(S.rep ? { ms: 0 } : { cur: this._pick(S), ms: 0 }); return; }"),
        ("if (A.ended()) { this.setState({ cur: ((S.cur || 0) + 1) % (this._nt || 9), ms: 0 }); return; }",
         "if (A.ended()) { this.setState({ cur: this._pick(S), ms: 0 }); return; }"),
        ("SVC.audio.sync(TR[cur].audio || ('demo:' + TR[cur].g), !!(this.state && this.state.playing));",
         "SVC.audio.sync(TR[cur].audio || ('demo:' + TR[cur].g), !!(this.state && this.state.playing), !!(this.state && this.state.rep));"),
        ("  _start() {", "  _pick(S) {\n    const n = this._nt || 9, c = S.cur || 0;\n    return S.shuf && n > 1 ? (c + 1 + Math.floor(Math.random() * (n - 1))) % n : (c + 1) % n;\n  }\n  _start() {"),
        ("nextTrack: () => this.setState({ cur: (cur + 1) % NT, ms: 0 }),",
         "nextTrack: () => this.setState({ cur: S.shuf && NT > 1 ? (cur + 1 + Math.floor(Math.random() * (NT - 1))) % NT : (cur + 1) % NT, ms: 0 }),"),
        ("toggleSing: () => this.setState({ sing: !sing }),",
         "toggleSing: () => { const gi = ['Trap', 'Funk', 'Sertanejo', 'Pagode', 'Pop', 'MPB', 'Rock', 'Gospel'].indexOf(TR[cur].g); this.setState({ sheet: false, sing: false, playing: false, sty: gi >= 0 ? gi : (S.sty || 0) }); location.hash = '#/gravar'; },\n      toggleShuf: () => this.setState({ shuf: !S.shuf }), shufOn: S.shuf ? 'true' : 'false', shufColor: S.shuf ? '@ACC@' : '@MUTED@',\n      toggleRep: () => this.setState({ rep: !S.rep }), repOn: S.rep ? 'true' : 'false', repColor: S.rep ? '@ACC@' : '@MUTED@',"),
    ]:
        assert js.count(a) >= 1, a[:50]
        js = js.replace(a, b)
    return js

_orig_base_js = gen_app.base_js
gen_app.base_js = base_js_real

_orig_parts = gen_app.player_parts
def player_parts_real():
    mini, sh = _orig_parts()
    for a, b in [
        ('aria-label="Aleatório" style="width:44px;height:44px;display:flex;align-items:center;justify-content:center;color:@MUTED@">',
         'aria-label="Aleatório" aria-pressed="{{ shufOn }}" onClick="{{ toggleShuf }}" style="width:44px;height:44px;display:flex;align-items:center;justify-content:center;color:{{ shufColor }};transition:color 160ms var(--ease-out),transform 120ms var(--ease-out)">'),
        ('aria-label="Repetir" style="width:44px;height:44px;display:flex;align-items:center;justify-content:center;color:@MUTED@">',
         'aria-label="Repetir faixa" aria-pressed="{{ repOn }}" onClick="{{ toggleRep }}" style="width:44px;height:44px;display:flex;align-items:center;justify-content:center;color:{{ repColor }};transition:color 160ms var(--ease-out),transform 120ms var(--ease-out)">'),
    ]:
        assert sh.count(a) == 1, a[:40]
        sh = sh.replace(a, b)
    return mini, sh
gen_app.player_parts = player_parts_real

# CSS extra
gen_app.HEAD = gen_app.HEAD.replace('</style>', (
    '@keyframes spin{to{transform:rotate(360deg)}}\nbutton{font:inherit;color:inherit}\n'
    '@keyframes shIn{from{transform:translate3d(0,100%,0)}to{transform:translate3d(0,0,0)}}\n'
    '@keyframes shOut{from{transform:translate3d(0,0,0)}to{transform:translate3d(0,100%,0)}}\n'
    '@keyframes scIn{from{opacity:0}to{opacity:1}}\n@keyframes scOut{from{opacity:1}to{opacity:0}}\n'
    '.sh-in{animation:shIn 460ms cubic-bezier(.32,.72,0,1) both}\n.sh-out{animation:shOut 260ms cubic-bezier(.32,.72,0,1) both}\n'
    '.sc-in{animation:scIn 320ms cubic-bezier(.23,1,.32,1) both}\n.sc-out{animation:scOut 260ms cubic-bezier(.23,1,.32,1) both}\n'
    '@media (prefers-reduced-motion:reduce){.sh-in,.sc-in{animation:scIn 200ms ease both}.sh-out,.sc-out{animation:scOut 160ms ease both}}\n'
    '.pick{cursor:pointer}.pick:focus-within{outline:2px solid @ACC@;outline-offset:3px}\n'
    '[tabindex="-1"]:focus{outline:none}\n'
    '</style>'), 1)

ICON = gen_app.ICON
ICON['camera'] = '<path d="M4 8.5A1.5 1.5 0 0 1 5.5 7H8l1.3-2h5.4L16 7h2.5A1.5 1.5 0 0 1 20 8.5v9a1.5 1.5 0 0 1-1.5 1.5h-13A1.5 1.5 0 0 1 4 17.5z"/><circle cx="12" cy="13" r="3.4"/>'

VERSION = 'v3'
AVATAR_IMG = ('<sc-if value="{{ hasPhoto }}" hint-placeholder-val="{{ false }}"><img src="{{ photo }}" alt="" draggable="false" '
              'style="position:absolute;top:0;left:0;width:100%;height:100%;object-fit:cover"></sc-if>')

def fmt_js():
    return "const fmt = (s) => Math.floor(s / 60) + ':' + String(Math.floor(s % 60)).padStart(2, '0');"

# ------------------------------------------------------------------ 1 · ENTRAR (conta de verdade)
def screen_entrar():
    s = gen_app.screen_entrar()
    i, j = s.index('<form class="rise"'), s.index('</form>') + len('</form>')
    form = (
     '<form class="rise" novalidate style="--d:150ms;display:flex;flex-direction:column;gap:12px;padding:0 24px;margin:0" onSubmit="{{ onSubmit }}">'
     '<sc-if value="{{ isUp }}" hint-placeholder-val="{{ true }}"><label data-key="name" style="display:flex;flex-direction:column;gap:6px;font:600 13px/1 @FONT@;color:@MUTED@">Nome'
     '<input type="text" name="name" autocomplete="name" enterkeyhint="next" placeholder="Como você quer ser chamado" style="height:48px;border:0;border-radius:12px;background:@SURF@;padding:0 16px;font:500 16px/1 @FONT@;color:@FG@"></label></sc-if>'
     '<label data-key="email" style="display:flex;flex-direction:column;gap:6px;font:600 13px/1 @FONT@;color:@MUTED@">E-mail'
     '<input type="email" name="email" inputmode="email" autocomplete="email" autocapitalize="none" autocorrect="off" enterkeyhint="next" placeholder="voce@email.com" style="height:48px;border:0;border-radius:12px;background:@SURF@;padding:0 16px;font:500 16px/1 @FONT@;color:@FG@"></label>'
     '<label data-key="pwd" style="display:flex;flex-direction:column;gap:6px;font:600 13px/1 @FONT@;color:@MUTED@">Senha'
     '<input type="password" name="password" autocomplete="{{ pwAuto }}" enterkeyhint="done" placeholder="{{ pwPh }}" style="height:48px;border:0;border-radius:12px;background:@SURF@;padding:0 16px;font:500 16px/1 @FONT@;color:@FG@"></label>'
     '<sc-if value="{{ isUp }}" hint-placeholder-val="{{ true }}"><button type="button" data-key="consent" role="checkbox" aria-checked="{{ consent }}" onClick="{{ consentToggle }}" class="press" style="display:flex;align-items:flex-start;gap:12px;text-align:left;padding:4px 0;min-height:44px">'
     '<span aria-hidden="true" style="position:relative;flex-shrink:0;width:24px;height:24px;margin-top:2px;border-radius:7px;background:{{ consentBg }};box-shadow:{{ consentRing }};transition:background-color 160ms var(--ease-out),box-shadow 160ms var(--ease-out)">'
     '<svg viewBox="0 0 24 24" width="24" height="24" fill="none" stroke="@ACCINK@" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" style="position:absolute;top:0;left:0;{{ consentFil }}"><path d="m6.5 12.5 3.6 3.6 7.4-8"/></svg></span>'
     '<span style="font:400 14px/1.4 @FONT@;color:@MUTED@;text-wrap:pretty">Autorizo usar minhas gravações para criar as minhas faixas. Posso apagar minha voz quando quiser.</span></button></sc-if>'
     '<sc-if value="{{ hasErr }}" hint-placeholder-val="{{ false }}"><p role="alert" style="margin:0;font:600 14px/1.35 @FONT@;color:@CORAL@;text-wrap:pretty">{{ err }}</p></sc-if>'
     '<button type="submit" class="press" aria-busy="{{ busy }}" style="display:flex;align-items:center;justify-content:center;height:54px;border-radius:14px;background:@ACC@;color:@ACCINK@;font:800 16px/1 @FONT@;transition:transform 120ms var(--ease-out)">{{ ctaLabel }}</button>'
     '</form>')
    s = s[:i] + form + s[j:]
    a = '<div class="rise" style="--d:210ms;display:flex;align-items:center;gap:12px;margin:0 24px;padding:12px 14px;border-radius:14px;background:@SURF@">'
    assert s.count(a) == 1
    s = s.replace(a, '<sc-if value="{{ isUp }}" hint-placeholder-val="{{ true }}">' + a)
    b = '<p class="rise" style="--d:250ms;'
    assert s.count(b) == 1
    s = s.replace(b, '</sc-if>' + b)
    k = s.index(b)
    e = s.index('</p>', k) + 4
    s = s[:k] + s[e:]
    h = 'Crie músicas cantadas com a sua própria voz.</p></header>'
    assert s.count(h) == 1
    seg = ('<div class="rise" role="group" aria-label="Acesso" style="--d:120ms;margin:0 24px;display:grid;grid-template-columns:1fr 1fr;gap:3px;height:44px;padding:3px;box-sizing:border-box;border-radius:12px;background:@SURF@">'
           '<button type="button" class="press" aria-pressed="{{ isUp }}" onClick="{{ goUp }}" style="border-radius:9px;font:700 14px/1 @FONT@;background:{{ upBg }};color:{{ upFg }};transition:background-color 180ms var(--ease-out),color 180ms var(--ease-out)">Criar conta</button>'
           '<button type="button" class="press" aria-pressed="{{ isIn }}" onClick="{{ goIn }}" style="border-radius:9px;font:700 14px/1 @FONT@;background:{{ inBg }};color:{{ inFg }};transition:background-color 180ms var(--ease-out),color 180ms var(--ease-out)">Entrar</button></div>')
    s = s.replace(h, h + seg)
    return s

EXTRA_ENTRAR_REAL = r'''
    const am = S.am || 'up', err = S.aerr || '', busy = !!S.abusy, consent = !!S.consent;
    const q = (n) => { const el = document.querySelector('#stage input[name=' + n + ']'); return el ? el.value : ''; };
    const submit = () => {
      if (busy) return;
      if (am === 'up' && !consent) { this.setState({ aerr: 'Marque a autorização da voz para criar a conta.' }); return; }
      this.setState({ abusy: true, aerr: '' });
      const f = { name: q('name'), email: q('email'), password: q('password') };
      (am === 'up' ? SVC.auth.signup(f) : SVC.auth.login(f)).then((r) => {
        if (r.ok) { GNON.resetState(); location.hash = '#/inicio'; }
        else this.setState({ abusy: false, aerr: r.error });
      }).catch(() => this.setState({ abusy: false, aerr: 'Não foi possível concluir. Tente de novo.' }));
    };
    const fan = (k, base) => 'translate3d(' + fx(-tx * 8 * k) + 'px,' + fx(Math.abs(tx) * -3) + 'px,0) rotate(' + fx(base + tx * 2.5 * k) + 'deg)';
    const EXTRA = {
      cA: view(6), cB: view(0), cC: view(4),
      fanA: fan(1, -10), fanB: fan(0.4, 0), fanC: fan(-1, 10),
      isUp: am === 'up', hasErr: !!err, err: err || ' ', busy: busy ? 'true' : 'false',
      pwAuto: am === 'up' ? 'new-password' : 'current-password',
      pwPh: am === 'up' ? 'Mínimo de 8 caracteres' : 'Sua senha',
      consent: consent ? 'true' : 'false',
      consentBg: consent ? '@ACC@' : 'transparent',
      consentRing: consent ? 'none' : 'inset 0 0 0 2px rgba(255,255,255,.35)',
      consentFil: swap(consent),
      consentToggle: () => this.setState({ consent: !consent, aerr: '' }),
      ctaLabel: busy ? 'Aguarde…' : (am === 'up' ? 'Criar conta' : 'Entrar'),
      onSubmit: (e) => { if (e && e.preventDefault) e.preventDefault(); submit(); },
      isIn: am === 'in',
      goUp: () => this.setState({ am: 'up', aerr: '' }), goIn: () => this.setState({ am: 'in', aerr: '' }),
      upBg: am === 'up' ? '@ACC@' : 'transparent', upFg: am === 'up' ? '@ACCINK@' : '@FG@',
      inBg: am === 'in' ? '@ACC@' : 'transparent', inFg: am === 'in' ? '@ACCINK@' : '@FG@'
    };'''

# ------------------------------------------------------------------ 2 · INÍCIO
def screen_inicio():
    s = gen_app.screen_inicio()
    for a, b in [('">RL</a>', '">{{ initials }}' + AVATAR_IMG + '</a>'),
                 ('aria-label="Seu perfil" style="text-decoration:none;', 'aria-label="Seu perfil" style="text-decoration:none;position:relative;overflow:hidden;'),
                 ('Sua voz está pronta', 'Sua voz, sua faixa'),
                 ('A IA canta com você.', 'Cante e o app cria a faixa.')]:
        assert s.count(a) == 1, a
        s = s.replace(a, b)
    return s

EXTRA_INICIO = "const U = (GNON.svc && GNON.svc.auth.user()) || { initials: '?' };\n    const EXTRA = { initials: U.initials, photo: U.photo || '', hasPhoto: !!U.photo };"

# ------------------------------------------------------------------ 3 · ESTÚDIO
def screen_criar():
    s = gen_app.screen_criar()
    for a, b in [('Sua voz está pronta', 'Use fones de ouvido'),
                 ('Modelo treinado com as suas gravações', 'A base toca enquanto você canta.')]:
        assert s.count(a) == 1, a
        s = s.replace(a, b)
    k = s.index('<div aria-hidden="true" style="position:absolute;left:0;right:0;bottom:0;height:190px')
    s = s[:k] + dock_fade(190) + (
     '<div class="dock" style="position:absolute;left:16px;right:16px;bottom:100px;z-index:4">'
     '<a class="press" href="AppGravar.dc.html" style="display:flex;align-items:center;justify-content:center;gap:10px;width:100%;height:54px;border-radius:14px;background:@ACC@;color:@ACCINK@;font:800 16px/1 @FONT@">'
     + svg_line('mic', 20, '2.2') + 'Cantar e gerar música</a>'
     '<sc-if value="{{ noMic }}" hint-placeholder-val="{{ false }}"><p role="alert" style="margin:8px 0 0;text-align:center;font:600 13px/1.3 @FONT@;color:@CORAL@">Este navegador não deixa gravar. Abra no Chrome ou no Safari, em um endereço https.</p></sc-if></div>')
    return s

EXTRA_CRIAR_REAL = r'''
    const sty = S.sty === undefined ? 0 : S.sty;
    const vi = S.vi === undefined ? 0 : S.vi;
    const LY = [
      'Acordei com a cidade cantando\nCada esquina virou refrão\nSe a noite é nossa, eu tô chegando\nCom a minha voz na contramão',
      'Luz de neon na calçada molhada\nTua voz me chama, eu respondo\nNão tem mais pressa, nem estrada\nSó o refrão girando no fundo',
      'Domingo cedo, a rua vazia\nUm violão e a vontade de ficar\nO que eu não disse virou melodia\nE a minha voz sabe onde chegar'
    ];
    const lyrics = S.lyrics === undefined ? LY[0] : S.lyrics;
    const STY = ['Trap', 'Funk', 'Sertanejo', 'Pagode', 'Pop', 'MPB', 'Rock', 'Gospel'];
    const VIS = [{ t: 'Privada', s: 'Só você' }, { t: 'Feats', s: 'Quem você escolher' }, { t: 'Pública', s: 'No seu perfil' }];
    const EXTRA = {
      noMic: !(GNON.svc && GNON.svc.canRecord),
      lyrics: lyrics,
      onLyrics: (e) => this.setState({ lyrics: e.target.value }),
      helpLyrics: () => { const n = ((S.ly || 0) + 1) % LY.length; this.setState({ ly: n, lyrics: LY[n] }); },
      styles: STY.map((label, i) => ({ label: label, on: sty === i ? 'true' : 'false', bg: sty === i ? '@ACC@' : '@SURF2@', fg: sty === i ? '@ACCINK@' : '@FG@', pick: () => this.setState({ sty: i }) })),
      vis: VIS.map((v, i) => ({ t: v.t, s: v.s, on: vi === i ? 'true' : 'false',
        ring: vi === i ? '0 0 0 2px @ACC@' : '0 0 0 1px @HAIR@',
        dotRing: vi === i ? 'inset 0 0 0 2px @ACC@' : 'inset 0 0 0 2px rgba(255,255,255,.35)',
        dotO: vi === i ? 1 : 0, dotS: vi === i ? 1 : 0.4, pick: () => this.setState({ vi: i }) }))
    };'''

# ------------------------------------------------------------------ 3b · CANTAR (gravação + mixagem)
def screen_gravar():
    return (
     '<div style="position:absolute;top:0;left:0;width:390px;height:844px;display:flex;flex-direction:column;padding:48px 0 24px;box-sizing:border-box">'
     '<header class="rise" style="--d:0ms;display:flex;align-items:center;justify-content:space-between;padding:0 8px">'
     '<a class="press" href="AppCriar.dc.html" aria-label="Voltar ao Estúdio" style="width:44px;height:44px;display:flex;align-items:center;justify-content:center">' + svg_line('down', 24, '2').replace('<svg ', '<svg style="transform:rotate(90deg)" ', 1) + '</a>'
     '<h1 style="margin:0;font:700 17px/1 @FONT@">Cantar</h1><span aria-hidden="true" style="width:44px"></span></header>'
     '<div class="rise" style="--d:40ms;display:flex;justify-content:center;margin-top:8px"><span style="height:30px;padding:0 14px;border-radius:15px;background:@SURF2@;display:flex;align-items:center;font:700 13px/1 @FONT@">{{ styleName }} · {{ bpm }} BPM</span></div>'
     '<section class="rise nosb" aria-label="Letra" style="--d:90ms;flex:1;min-height:0;overflow-y:auto;padding:22px 28px 0">'
     '<p style="margin:0;white-space:pre-line;text-align:center;font:800 24px/1.35 @FONT@;letter-spacing:-.01em;text-wrap:balance">{{ lyricsText }}</p></section>'
     '<section style="display:flex;flex-direction:column;align-items:center;gap:14px;padding:12px 24px 0">'
     '<div class="mono" aria-live="polite" style="height:76px;display:flex;align-items:center;justify-content:center;font:800 60px/1 @FONT@;color:@ACC@">{{ bigText }}</div>'
     '<button type="button" class="press" onClick="{{ onBtn }}" aria-label="{{ btnLabel }}" style="position:relative;width:96px;height:96px;border-radius:50%;background:@ACC@;color:@ACCINK@;display:flex;align-items:center;justify-content:center;{{ btnStyle }}">'
     '<span aria-hidden="true" style="position:absolute;top:-10px;left:-10px;right:-10px;bottom:-10px;border-radius:50%;box-shadow:0 0 0 2px @ACC@;opacity:{{ ringO }};transform:scale({{ ring }});transition:transform 90ms linear,opacity 200ms var(--ease-out)"></span>'
     '<sc-if value="{{ showMic }}" hint-placeholder-val="{{ true }}"><span aria-hidden="true" style="display:flex">' + svg_line('mic', 38, '2.2') + '</span></sc-if>'
     '<sc-if value="{{ showStop }}" hint-placeholder-val="{{ false }}"><span aria-hidden="true" style="width:30px;height:30px;border-radius:8px;background:@ACCINK@"></span></sc-if>'
     '<sc-if value="{{ showSpin }}" hint-placeholder-val="{{ false }}"><span aria-hidden="true" style="width:34px;height:34px;border-radius:50%;border:4px solid rgba(5,5,7,.25);border-top-color:@ACCINK@;animation:spin 800ms linear infinite"></span></sc-if></button>'
     '<p role="status" aria-live="polite" style="margin:0;min-height:44px;max-width:300px;text-align:center;font:500 14px/1.4 @FONT@;color:{{ hintColor }};text-wrap:balance">{{ hint }}</p>'
     '<p style="margin:0;font:400 12px/1.3 @FONT@;color:@MUTED2@;text-align:center">Sua gravação fica só neste aparelho.</p></section></div>')

EXTRA_GRAVAR = r'''
    const rs = S.rs || 'idle';
    const STY = ['Trap', 'Funk', 'Sertanejo', 'Pagode', 'Pop', 'MPB', 'Rock', 'Gospel'];
    const style = STY[S.sty === undefined ? 0 : S.sty];
    const lyrics = S.lyrics === undefined ? '@LY0@' : S.lyrics;
    const VISK = ['priv', 'feat', 'pub'];
    const clock = (n) => Math.floor(n / 60) + ':' + String(Math.floor(n % 60)).padStart(2, '0');
    const halt = () => { if (this._lv) { clearInterval(this._lv); this._lv = 0; } SVC.engine.cancel(); };
    const fail = (m) => { halt(); this.setState({ rs: 'err', rerr: m, quiet: false }); };
    const stop = () => {
      if (this._lv) { clearInterval(this._lv); this._lv = 0; }
      const take = SVC.engine.finish();
      if (!take) return;
      if (take.seconds < 3) { fail('A gravação ficou curta demais. Cante por pelo menos 3 segundos.'); return; }
      if (take.peak < 0.004) { fail('Não captei a sua voz: o microfone enviou silêncio. Confira qual microfone o navegador está usando, chegue mais perto e tente de novo.'); return; }
      this.setState({ rs: 'proc', lvl: 0 });
      const first = lyrics.split('\n')[0].trim();
      const title = (first ? first.slice(0, 30) : 'Faixa de ' + new Date().toLocaleDateString('pt-BR'));
      SVC.render(take).then((r) => SVC.saveTrack({ title: title, style: style, bpm: SVC.bpm(style), lyrics: lyrics, vis: VISK[S.vi || 0], dur: r.dur, audio: r.blob }))
        .then((rec) => { this.setState({ rs: 'idle', newId: rec.id, toast: 'Faixa criada com a sua voz' }); location.hash = '#/biblioteca'; })
        .catch(() => fail('Não consegui criar a faixa. Tente de novo.'));
    };
    const start = () => {
      this.setState({ rs: 'ask', cnt: 4, secs: 0, lvl: 0, rerr: '', quiet: false, playing: false });
      this._qn = 0;
      SVC.engine.begin(style, {
        onCount: (n) => this.setState({ rs: 'count', cnt: n }),
        onRecording: () => this.setState({ rs: 'rec' }),
        onLimit: () => stop(),
        onStall: (k) => fail(k === 'audio' ? 'O navegador bloqueou o áudio. Toque em "Começar a cantar" para tentar de novo.' : 'O microfone abriu, mas não chegou som. Feche outros apps que usam o microfone, confira qual microfone o navegador está usando e tente de novo.')
      }).then(() => {
        this._lv = setInterval(() => {
          const l = SVC.engine.level();
          this._qn = (this.state.rs === 'rec' && l < 0.04) ? (this._qn || 0) + 1 : 0;
          this.setState({ lvl: l, secs: SVC.engine.secs(), quiet: this._qn > 30 });
        }, 80);
      }).catch((e) => {
        const n = e && e.name;
        fail(n === 'NotAllowedError' || n === 'SecurityError' ? 'O microfone está bloqueado. Libere o acesso no cadeado ao lado do endereço e tente de novo.'
          : n === 'AudioBlocked' ? 'O navegador bloqueou o áudio. Toque em "Começar a cantar" para tentar de novo.'
          : n === 'NotReadableError' || n === 'AbortError' ? 'O microfone está sendo usado por outro app. Feche o outro app e tente de novo.'
          : n === 'NotFoundError' || n === 'OverconstrainedError' ? 'Não encontrei um microfone para gravar.'
          : 'Não consegui ligar o microfone' + (n ? ' (' + n + ')' : '') + '. Tente de novo.');
      });
    };
    const busy = rs === 'ask' || rs === 'count' || rs === 'proc';
    const HINT = {
      idle: 'Use fones de ouvido. Toque para começar: a base toca um compasso e você canta.',
      ask: 'Permita o uso do microfone no aviso do navegador.',
      count: 'Prepare-se…', rec: S.quiet ? 'Estou ouvindo pouco som. Chegue mais perto do microfone.' : 'Cantando… toque no quadrado para terminar.',
      proc: 'Criando a faixa com a sua voz…', err: S.rerr || ''
    };
    const EXTRA = {
      styleName: style, bpm: SVC.bpm(style), lyricsText: lyrics,
      bigText: rs === 'count' ? String(S.cnt || 4) : (rs === 'rec' ? clock(S.secs || 0) : ' '),
      btnLabel: rs === 'rec' ? 'Terminar gravação' : (rs === 'proc' ? 'Criando faixa' : (rs === 'ask' ? 'Aguardando o microfone' : 'Começar a cantar')),
      btnStyle: busy ? 'opacity:.55;pointer-events:none;transition:opacity 200ms var(--ease-out)' : 'transition:opacity 200ms var(--ease-out),transform 120ms var(--ease-out)',
      onBtn: () => { if (rs === 'rec') stop(); else if (rs === 'idle' || rs === 'err') start(); },
      ring: 1 + (S.lvl || 0) * 0.45, ringO: rs === 'rec' ? 0.9 : 0,
      showMic: rs === 'idle' || rs === 'err' || rs === 'count' || rs === 'ask', showStop: rs === 'rec', showSpin: rs === 'proc',
      hint: HINT[rs] || '', hintColor: rs === 'err' || (rs === 'rec' && S.quiet) ? '@CORAL@' : '@MUTED@'
    };'''.replace('@LY0@', LY0)

# ------------------------------------------------------------------ 4 · BIBLIOTECA (faixas reais)
def screen_biblioteca():
    row = ('<article class="rise" style="--d:{{ r.d }}ms;display:flex;flex-direction:column;gap:2px;padding:0 0 4px;border-bottom:1px solid @HAIR@">'
           '<button type="button" class="press" onClick="{{ r.play }}" style="display:flex;align-items:center;gap:12px;width:100%;padding:8px 0;text-align:left;min-width:0">'
           + cover('r', 56, 6, 'shapes') +
           '<span style="display:flex;flex-direction:column;gap:3px;min-width:0;flex:1"><span style="display:flex;align-items:center;gap:8px;min-width:0">'
           '<span class="ell" style="font:700 16px/1.2 @FONT@;color:{{ r.titleC }}">{{ r.t }}</span>'
           '<sc-if value="{{ r.isNew }}" hint-placeholder-val="{{ false }}"><span style="flex-shrink:0;height:18px;padding:0 6px;border-radius:5px;background:@ACC@;color:@ACCINK@;font:800 10px/18px @FONT@;letter-spacing:.06em">NOVA</span></sc-if></span>'
           '<span class="ell" style="font:500 13px/1.2 @FONT@;color:@MUTED@">{{ r.status }}</span></span>'
           '<span aria-hidden="true" style="width:44px;height:44px;border-radius:50%;background:@SURF2@;display:flex;align-items:center;justify-content:center;flex-shrink:0">' + svg_fill('play', 16) + '</span></button>'
           '<sc-if value="{{ r.showActions }}" hint-placeholder-val="{{ true }}"><div style="display:flex;flex-wrap:wrap;gap:8px;padding:0 0 10px 68px">'
           '<button type="button" class="press" onClick="{{ r.pub }}" style="height:44px;padding:0 14px;border-radius:22px;background:{{ r.pubBg }};color:{{ r.pubFg }};font:700 13px/1 @FONT@">{{ r.pubLabel }}</button>'
           '<a class="press" href="AppFeat.dc.html" onClick="{{ r.feat }}" style="display:flex;align-items:center;height:44px;padding:0 14px;border-radius:22px;background:@SURF2@;font:700 13px/1 @FONT@">Enviar em Feat</a>'
           '<button type="button" class="press" onClick="{{ r.askDel }}" aria-label="Apagar {{ r.t }}" style="height:44px;padding:0 10px;font:700 13px/1 @FONT@;color:@MUTED@">Apagar</button></div></sc-if>'
           '<sc-if value="{{ r.confirm }}" hint-placeholder-val="{{ false }}"><div role="alert" style="display:flex;align-items:center;gap:8px;flex-wrap:wrap;padding:0 0 10px 68px">'
           '<span style="font:600 13px/1.2 @FONT@">Apagar esta faixa?</span>'
           '<button type="button" class="press" onClick="{{ r.del }}" style="height:44px;padding:0 14px;border-radius:22px;background:@CORAL@;color:@ACCINK@;font:700 13px/1 @FONT@">Apagar</button>'
           '<button type="button" class="press" onClick="{{ r.cancel }}" style="height:44px;padding:0 14px;border-radius:22px;background:@SURF2@;font:700 13px/1 @FONT@">Cancelar</button></div></sc-if>'
           '</article>')
    return (
     '<div class="nosb" onScroll="{{ onScroll }}" style="position:absolute;top:0;left:0;width:390px;height:844px;overflow-y:auto;overflow-x:hidden">'
     '<div style="position:relative;width:390px;padding:56px 0 230px;display:flex;flex-direction:column;gap:14px">'
     '<header class="rise" style="--d:0ms;display:flex;flex-direction:column;gap:6px;padding:0 20px">'
     '<h1 style="margin:0;font:800 34px/1.05 @FONT@;letter-spacing:-.03em">Biblioteca</h1>'
     '<p style="margin:0;font:400 15px/1.4 @FONT@;color:@MUTED@;text-wrap:pretty">Tudo nasce privado. Só vai para o seu perfil o que você publicar.</p></header>'
     '<div class="rise" style="--d:40ms;margin:0 -4px">' + chip_row('chips') + '</div>'
     '<section aria-label="Suas faixas" style="display:flex;flex-direction:column;padding:0 20px">'
     '<sc-for list="{{ rows }}" as="r" hint-placeholder-count="3">' + row + '</sc-for>'
     '<sc-if value="{{ emptyAll }}" hint-placeholder-val="{{ false }}"><div style="margin:12px 0 0;padding:24px 20px;border-radius:16px;background:@SURF@;display:flex;flex-direction:column;align-items:center;gap:14px;text-align:center">'
     '<p style="margin:0;font:700 17px/1.3 @FONT@">Sua biblioteca está vazia</p>'
     '<p style="margin:0;font:400 14px/1.45 @FONT@;color:@MUTED@;text-wrap:balance">Cante uma música no Estúdio e o app cria a faixa com a sua voz.</p>'
     '<a class="press" href="AppCriar.dc.html" style="display:flex;align-items:center;height:48px;padding:0 20px;border-radius:24px;background:@ACC@;color:@ACCINK@;font:800 15px/1 @FONT@">Ir para o Estúdio</a></div></sc-if>'
     '<sc-if value="{{ emptyFilter }}" hint-placeholder-val="{{ false }}"><p style="margin:24px 0 0;text-align:center;font:500 15px/1.4 @FONT@;color:@MUTED@">Nenhuma faixa aqui ainda.</p></sc-if>'
     '</section></div></div>'
     '<div role="status" aria-live="polite" style="position:absolute;left:0;right:0;bottom:164px;display:flex;justify-content:center;z-index:6;pointer-events:none">'
     '<span style="height:40px;padding:0 16px;border-radius:20px;background:@FG@;color:@BG@;display:flex;align-items:center;font:700 14px/1 @FONT@;opacity:{{ toastO }};transform:{{ toastT }};transition:opacity 200ms var(--ease-out),transform 200ms var(--ease-out)">{{ toast }}</span></div>')

EXTRA_BIBLIOTECA_REAL = r'''
    const flt = S.flt || 0;
    const toastMsg = S.toast || '';
    const say = (m) => { if (this._tt) clearTimeout(this._tt); this.setState({ toast: m }); this._tt = setTimeout(() => this.setState({ toast: '' }), 2200); };
    if (S.toast && !this._tt && !this._seen) { this._seen = 1; this._tt = setTimeout(() => this.setState({ toast: '' }), 2600); }
    const LBL = { priv: 'Privada', feat: 'Em feat', pub: 'Pública' };
    const KIND = [null, 'priv', 'feat', 'pub'];
    const base = TR0.length;
    const mine = SVC.userTracks().slice().sort((a, b) => a.created - b.created);
    const rowsAll = mine.map((t, k) => Object.assign(view(base + k), {
      d: 60 + Math.min(k, 6) * 40, kind: t.vis, isNew: S.newId === t.id,
      status: LBL[t.vis] + ' · ' + t.style + ' · ' + fmt(t.dur),
      showActions: S.delId !== t.id, confirm: S.delId === t.id,
      pubLabel: t.vis === 'pub' ? 'Tirar do perfil' : 'Publicar no perfil',
      pubBg: t.vis === 'pub' ? '@SURF2@' : '@ACC@', pubFg: t.vis === 'pub' ? '@FG@' : '@ACCINK@',
      pub: () => { const to = t.vis === 'pub' ? 'priv' : 'pub'; SVC.setVis(t.id, to); say(to === 'pub' ? 'Publicada no seu perfil' : 'Voltou a ser privada'); },
      feat: () => this.setState({ featId: t.id }),
      askDel: () => this.setState({ delId: t.id }),
      cancel: () => this.setState({ delId: null }),
      del: () => {
        const ci = S.cur || 0, di = base + k, patch = { delId: null };
        if (di < ci) patch.cur = ci - 1; else if (di === ci) { patch.cur = 0; patch.playing = false; patch.ms = 0; }
        SVC.deleteTrack(t.id); this.setState(patch); say('Faixa apagada');
      }
    })).reverse();
    const rows = rowsAll.filter((r) => flt === 0 || r.kind === KIND[flt]);
    const FL = ['Todas', 'Privadas', 'Em feat', 'Públicas'];
    const EXTRA = {
      rows: rows, emptyAll: mine.length === 0, emptyFilter: mine.length > 0 && rows.length === 0,
      chips: FL.map((label, i) => ({ label: label, on: flt === i ? 'true' : 'false', bg: flt === i ? '@ACC@' : '@SURF2@', fg: flt === i ? '@ACCINK@' : '@FG@', pick: () => this.setState({ flt: i }) })),
      toast: toastMsg || ' ', toastO: toastMsg ? 1 : 0, toastT: toastMsg ? 'translateY(0px)' : 'translateY(8px)'
    };'''

# ------------------------------------------------------------------ 5 · FEAT
def screen_feat():
    s = gen_app.screen_feat()
    a = 'Privada · {{ trk.g }}'
    assert s.count(a) == 1
    s = s.replace(a, '{{ trkStatus }} · {{ trk.g }}')
    b = '<p style="margin:0;font:400 14px/1.45 @FONT@;color:@MUTED@;text-wrap:pretty">A faixa continua privada. Só os feats que você marcar vão poder ouvir.</p>'
    assert s.count(b) == 1
    s = s.replace(b, b + '<p style="margin:0;font:500 12px/1.4 @FONT@;color:@MUTED2@;text-wrap:pretty">Prévia: os feats desta lista são de exemplo. A comunidade entre pessoas entra quando o app tiver servidor.</p>')
    return s

def extra_feat():
    e = gen_app.EXTRA_FEAT
    a = "      trk: view(1),\n"
    assert e.count(a) == 1
    e = e.replace(a, "      trk: view(featIdx), trkStatus: featTrack ? ({ priv: 'Privada', feat: 'Em feat', pub: 'Pública' }[featTrack.vis]) : 'Privada',\n")
    b = "    const count = FE.filter"
    assert e.count(b) == 1
    e = e.replace(b, """    const ul = SVC.userTracks().slice().sort((x, y) => x.created - y.created);
    const featTrack = ul.find((t) => t.id === S.featId) || ul[ul.length - 1] || null;
    const featIdx = featTrack ? TR0.length + ul.indexOf(featTrack) : 1;
""" + b)
    c = "send: () => { if (count > 0) this.setState({ sent: true }); }"
    assert e.count(c) == 1
    e = e.replace(c, "send: () => { if (count > 0) { if (featTrack && featTrack.vis === 'priv') SVC.setVis(featTrack.id, 'feat'); this.setState({ sent: true }); } }")
    return e

# ------------------------------------------------------------------ 6 · PERFIL
def edit_sheet():
    fld = 'height:48px;border:0;border-radius:12px;background:@SURF@;padding:0 16px;font:500 16px/1 @FONT@;color:@FG@'
    lab = 'display:flex;flex-direction:column;gap:6px;font:600 13px/1 @FONT@;color:@MUTED@'
    return (
     '<sc-if value="{{ editOn }}" hint-placeholder-val="{{ false }}">'
     '<div aria-hidden="true" onClick="{{ closeEdit }}" class="{{ scrimCls }}" style="position:absolute;top:0;left:0;width:390px;height:844px;background:rgba(0,0,0,.62);z-index:30"></div>'
     '<div role="dialog" aria-modal="true" aria-label="Editar perfil" tabindex="-1" class="{{ sheetCls }}" style="position:absolute;left:0;right:0;bottom:0;top:44px;z-index:31;display:flex;flex-direction:column;border-radius:22px 22px 0 0;background:@SOLID@;box-shadow:0 -1px 0 @HAIR@">'
     '<header style="display:flex;align-items:center;justify-content:space-between;padding:8px 8px 0;flex-shrink:0">'
     '<button type="button" class="press" onClick="{{ closeEdit }}" style="min-width:44px;height:44px;padding:0 12px;font:600 15px/1 @FONT@;color:@MUTED@">Cancelar</button>'
     '<h2 style="margin:0;font:700 17px/1 @FONT@">Editar perfil</h2>'
     '<button type="button" class="press" onClick="{{ saveEdit }}" aria-busy="{{ ebusy }}" style="min-width:44px;height:44px;padding:0 12px;font:700 15px/1 @FONT@;color:@ACC@">{{ saveLabel }}</button></header>'
     '<div class="nosb" style="flex:1;min-height:0;overflow-y:auto;overflow-x:hidden;padding:14px 20px 48px;display:flex;flex-direction:column;gap:20px">'
     '<div style="display:flex;flex-direction:column;align-items:center;gap:10px">'
     '<label for="gnon-photo" class="pick press" aria-label="Trocar a foto do perfil" style="position:relative;display:flex;align-items:center;justify-content:center;width:104px;height:104px;border-radius:50%;overflow:hidden;background:@LAV@;color:@ACCINK@;font:800 34px/1 @FONT@">'
     '{{ efInitials }}<sc-if value="{{ efHasPhoto }}" hint-placeholder-val="{{ false }}"><img src="{{ efPhoto }}" alt="" draggable="false" style="position:absolute;top:0;left:0;width:100%;height:100%;object-fit:cover"></sc-if>'
     '<span aria-hidden="true" style="position:absolute;left:0;right:0;bottom:0;height:34px;background:rgba(5,5,7,.58);display:flex;align-items:center;justify-content:center;color:#F5F5F7">' + svg_line('camera', 18, '2') + '</span></label>'
     '<input id="gnon-photo" type="file" accept="image/*" onChange="{{ onPhoto }}" style="position:absolute;width:1px;height:1px;opacity:0;overflow:hidden;pointer-events:none">'
     '<div style="display:flex;align-items:center;gap:4px">'
     '<label for="gnon-photo" class="pick press" style="display:flex;align-items:center;height:44px;padding:0 14px;border-radius:22px;font:700 14px/1 @FONT@;color:@ACC@">{{ photoLabel }}</label>'
     '<sc-if value="{{ efHasPhoto }}" hint-placeholder-val="{{ false }}"><button type="button" class="press" onClick="{{ dropPhoto }}" style="height:44px;padding:0 14px;border-radius:22px;font:700 14px/1 @FONT@;color:@MUTED@">Remover foto</button></sc-if></div></div>'
     '<label style="' + lab + '">Nome<input type="text" name="ename" autocomplete="name" maxlength="40" enterkeyhint="next" value="{{ efName }}" onInput="{{ onName }}" style="' + fld + '"></label>'
     '<label style="' + lab + '">Usuário'
     '<span style="position:relative;display:block"><span aria-hidden="true" style="position:absolute;left:16px;top:0;height:48px;display:flex;align-items:center;font:500 16px/1 @FONT@;color:@MUTED2@">@</span>'
     '<input type="text" name="ehandle" autocomplete="username" autocapitalize="none" autocorrect="off" spellcheck="false" maxlength="20" enterkeyhint="next" value="{{ efHandle }}" onInput="{{ onHandle }}" style="width:100%;box-sizing:border-box;' + fld + ';padding-left:34px"></span>'
     '<span style="font:400 12px/1.3 @FONT@;color:@MUTED2@">Letras minúsculas, números, ponto e _. De 3 a 20 caracteres.</span></label>'
     '<label style="' + lab + '">Bio'
     '<textarea name="ebio" rows="3" maxlength="120" spellcheck="false" value="{{ efBio }}" onInput="{{ onBio }}" style="width:100%;box-sizing:border-box;border:0;border-radius:12px;background:@SURF@;padding:14px 16px;font:500 16px/1.45 @FONT@;color:@FG@;resize:none"></textarea>'
     '<span class="mono" style="align-self:flex-end;font:500 12px/1 @FONT@;color:@MUTED2@">{{ efBioN }}/120</span></label>'
     '<sc-if value="{{ efHasErr }}" hint-placeholder-val="{{ false }}"><p role="alert" style="margin:0;font:600 14px/1.35 @FONT@;color:@CORAL@;text-wrap:pretty">{{ efErr }}</p></sc-if>'
     '<button type="button" class="press" onClick="{{ saveEdit }}" style="display:flex;align-items:center;justify-content:center;height:54px;border-radius:14px;background:@ACC@;color:@ACCINK@;font:800 16px/1 @FONT@;transition:transform 120ms var(--ease-out)">{{ saveBtn }}</button>'
     '</div></div></sc-if>')

def screen_perfil():
    s = gen_app.screen_perfil()
    for a, b in [('>@rafalima</span>', '>@{{ handle }}</span>'),
                 ('<span aria-hidden="true" style="width:88px;height:88px;', '<span aria-hidden="true" style="position:relative;overflow:hidden;width:88px;height:88px;'),
                 ('<p style="margin:0;font:400 15px/1.4 @FONT@;color:@MUTED@;text-wrap:pretty">Cantando as minhas próprias letras, com a minha própria voz.</p>',
                  '<sc-if value="{{ showBio }}" hint-placeholder-val="{{ true }}"><p style="margin:0;font:400 15px/1.4 @FONT@;color:{{ bioColor }};text-wrap:pretty;white-space:pre-line">{{ bioText }}</p></sc-if>'),
                 ('<button type="button" class="press" onClick="{{ primary }}"', '<button type="button" id="gnon-edit" class="press" onClick="{{ primary }}"'),
                 ('>Rafa Lima</h1>', '>{{ uname }}</h1>'),
                 ('flex-shrink:0">RL</span>', 'flex-shrink:0">{{ initials }}' + AVATAR_IMG + '</span>'),
                 ('>12</span>', '>{{ nFollowing }}</span>'),
                 ('>4</span>', '>{{ nFeats }}</span>')]:
        assert s.count(a) == 1, a
        s = s.replace(a, b)
    a = '<sc-if value="{{ owner }}" hint-placeholder-val="{{ true }}"><div class="rise" style="--d:60ms'
    assert s.count(a) == 1
    s = s.replace(a, a.replace('{{ owner }}', '{{ showNotice }}'))
    a = '</sc-for></div><sc-if value="{{ owner }}"'
    assert s.count(a) == 1
    s = s.replace(a, '</sc-for></div><sc-if value="{{ noPub }}" hint-placeholder-val="{{ false }}"><p style="margin:0;font:400 14px/1.4 @FONT@;color:@MUTED@">Nenhuma faixa pública ainda.</p></sc-if><sc-if value="{{ owner }}"')
    k = s.rindex('</section></div></div>')
    acc = ('</section>'
     '<sc-if value="{{ owner }}" hint-placeholder-val="{{ true }}"><section class="rise" aria-label="Conta" style="--d:140ms;display:flex;flex-direction:column;gap:8px;padding:0 20px">'
     '<button type="button" class="press" onClick="{{ askWipe }}" style="display:flex;align-items:center;min-height:48px;padding:0 16px;border-radius:14px;background:@SURF@;font:700 14px/1 @FONT@;text-align:left">Apagar minhas gravações</button>'
     '<sc-if value="{{ wipeAsk }}" hint-placeholder-val="{{ false }}"><div role="alert" style="display:flex;flex-direction:column;gap:10px;padding:14px;border-radius:14px;background:@SURF@">'
     '<p style="margin:0;font:400 14px/1.4 @FONT@;color:@MUTED@;text-wrap:pretty">Isso apaga todas as suas faixas e as gravações de voz deste aparelho. Não dá para desfazer.</p>'
     '<div style="display:flex;gap:8px"><button type="button" class="press" onClick="{{ wipe }}" style="flex:1;height:44px;border-radius:22px;background:@CORAL@;color:@ACCINK@;font:700 14px/1 @FONT@">Apagar tudo</button>'
     '<button type="button" class="press" onClick="{{ cancelWipe }}" style="flex:1;height:44px;border-radius:22px;background:@SURF2@;font:700 14px/1 @FONT@">Cancelar</button></div></div></sc-if>'
     '<button type="button" class="press" onClick="{{ logout }}" style="display:flex;align-items:center;min-height:48px;padding:0 16px;border-radius:14px;background:@SURF@;font:700 14px/1 @FONT@;text-align:left;color:@MUTED@">Sair da conta</button>'
     '<p style="margin:6px 0 0;text-align:center;font:500 12px/1 @FONT@;color:@MUTED2@">GNON PRO MUSIC · ' + VERSION + '</p>'
     '</section></sc-if>')
    return s[:k] + acc + s[k + len('</section>'):] + edit_sheet()

def extra_perfil():
    e = gen_app.EXTRA_PERFIL
    i = e.index("    const st = S.st")
    j = e.index("    const visitor")
    e = e[:i] + """    const U = SVC.auth.user() || { name: '', handle: '', bio: '', photo: '', initials: '?', following: [] };
    const ES = S.edit;
    const closeEdit = () => {
      if (S.edit !== 'open') return;
      this.setState({ edit: 'closing' });
      setTimeout(() => { if (S.edit === 'closing') { this.setState({ edit: null }); const b = document.getElementById('gnon-edit'); if (b) b.focus({ preventScroll: true }); } }, 270);
    };
    const openEdit = () => {
      this.setState({ edit: 'open', efn: U.name, efh: U.handle, efb: U.bio || '', efp: U.photo || '', eerr: '', ebusy: false, ephb: false });
      setTimeout(() => { const d = document.querySelector('#stage [role=dialog]'); if (d) d.focus({ preventScroll: true }); }, 40);
    };
    if (!this._ek) { this._ek = (ev) => { if (ev.key === 'Escape' && this.state.edit === 'open') closeEdit(); }; window.addEventListener('keydown', this._ek); }
    const saveEdit = () => {
      if (S.ebusy || S.ephb) return;
      this.setState({ ebusy: true, eerr: '' });
      SVC.auth.updateProfile({ name: S.efn, handle: S.efh, bio: S.efb, photo: S.efp }).then((r) => {
        if (r.ok) { this.setState({ ebusy: false }); closeEdit(); } else this.setState({ ebusy: false, eerr: r.error });
      });
    };
    const efp = S.efp || '', efn = S.efn === undefined ? '' : S.efn;
    const parts = efn.trim().split(/\\s+/);
    const efInitials = ((parts[0] || '?')[0] + (parts.length > 1 ? parts[parts.length - 1][0] : '')).toUpperCase();
    const ul = SVC.userTracks().slice().sort((a, b) => a.created - b.created);
    const base = TR0.length;
    const pubIdx = [];
    ul.forEach((t, k) => { if (t.vis === 'pub') pubIdx.push(base + k); });
    const hidden = ul.length - pubIdx.length;
""" + e[j:]
    a = "      pubRows: pubIds.map(view), hiddenLabel: hidden === 1 ? '1 faixa privada ou em feat não aparece aqui.' : hidden + ' faixas privadas ou em feat não aparecem aqui.',\n"
    assert e.count(a) == 1
    e = e.replace(a, """      pubRows: pubIdx.reverse().map(view), noPub: pubIdx.length === 0,
      hiddenLabel: hidden === 1 ? '1 faixa privada ou em feat não aparece aqui.' : hidden + ' faixas privadas ou em feat não aparecem aqui.',
      showNotice: !visitor && hidden > 0,
      handle: U.handle, uname: U.name, initials: U.initials, nFollowing: U.following.length, nFeats: 0,
      photo: U.photo || '', hasPhoto: !!U.photo,
      showBio: visitor ? !!U.bio : true, bioText: U.bio || 'Adicione uma bio para o seu perfil.', bioColor: U.bio ? '@MUTED@' : '@MUTED2@',
      editOn: ES === 'open' || ES === 'closing', sheetCls: ES === 'closing' ? 'sh-out' : 'sh-in', scrimCls: ES === 'closing' ? 'sc-out' : 'sc-in',
      closeEdit: closeEdit, saveEdit: saveEdit, ebusy: S.ebusy ? 'true' : 'false', saveLabel: S.ebusy ? 'Salvando…' : 'Salvar', saveBtn: S.ebusy ? 'Salvando…' : 'Salvar alterações',
      efName: efn, efHandle: S.efh === undefined ? '' : S.efh, efBio: S.efb === undefined ? '' : S.efb, efBioN: String((S.efb || '').length),
      efPhoto: efp, efHasPhoto: !!efp, efInitials: efInitials, efHasErr: !!S.eerr, efErr: S.eerr || ' ',
      photoLabel: S.ephb ? 'Processando…' : (efp ? 'Trocar foto' : 'Escolher foto'),
      onName: (e) => this.setState({ efn: e.target.value, eerr: '' }),
      onHandle: (e) => { const v = String(e.target.value).toLowerCase().replace(/^@+/, '').replace(/[^a-z0-9._]/g, '').slice(0, 20); if (e.target.value !== v) e.target.value = v; this.setState({ efh: v, eerr: '' }); },
      onBio: (e) => this.setState({ efb: e.target.value, eerr: '' }),
      dropPhoto: () => this.setState({ efp: '', eerr: '' }),
      onPhoto: (e) => {
        const f = e.target.files && e.target.files[0]; e.target.value = '';
        if (!f) return;
        this.setState({ ephb: true, eerr: '' });
        SVC.photoFromFile(f).then((d) => this.setState({ efp: d, ephb: false }))
          .catch(() => this.setState({ ephb: false, eerr: 'Não consegui abrir essa imagem. Escolha uma foto JPG ou PNG.' }));
      },
      wipeAsk: !!S.wipe, askWipe: () => this.setState({ wipe: !S.wipe }), cancelWipe: () => this.setState({ wipe: false }),
      wipe: () => { SVC.clearMine().then(() => this.setState({ wipe: false, cur: 0, playing: false, ms: 0 })); },
      logout: () => { SVC.auth.logout(); GNON.resetState(); location.hash = '#/entrar'; },
""")
    b = "owner: !visitor, followers: follow ? '9' : '8',"
    assert e.count(b) == 1
    e = e.replace(b, "owner: !visitor, followers: follow ? '1' : '0',")
    c = "primary: () => { if (visitor) this.setState({ follow: !follow }); }"
    assert e.count(c) == 1
    e = e.replace(c, "primary: () => { if (visitor) this.setState({ follow: !follow }); else openEdit(); }")
    return e

SCREENS = [
 ('AppEntrar',     lambda: page(screen_entrar(), None, False, EXTRA_ENTRAR_REAL)),
 ('AppInicio',     lambda: page(screen_inicio(), 'home', True, EXTRA_INICIO, gen_app.LISTS_INICIO)),
 ('AppCriar',      lambda: page(screen_criar(), 'mic', False, EXTRA_CRIAR_REAL)),
 ('AppGravar',     lambda: page(screen_gravar(), None, False, EXTRA_GRAVAR)),
 ('AppBiblioteca', lambda: page(screen_biblioteca(), 'disc', True, EXTRA_BIBLIOTECA_REAL)),
 ('AppFeat',       lambda: page(screen_feat(), None, False, extra_feat())),
 ('AppPerfil',     lambda: page(screen_perfil(), 'user', True, extra_perfil())),
]

if __name__ == '__main__':
    for name, fn in SCREENS:
        html = fn()
        open(os.path.join(OUT, name + '.dc.html'), 'w', encoding='utf-8').write(html)
        print(name, len(html))
