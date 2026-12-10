#!/usr/bin/env python3
"""GNON PRO MUSIC — 6 telas no estilo A (Noite) com a paleta da versão neon.
Reusa as peças de gen.py (capas gráficas, mini-player, sheet 'Tocando agora', movimento)."""
import os, re
import gen
from gen import ICON, svg_line, svg_fill, swap_pair, OUTL, TABS

OUT = gen.OUT

TOKN = dict(gen.TOK['A'])
TOKN.update(dict(
  TITLE='GNON PRO MUSIC', BG='#0A0A0C', FG='#F5F5F7', MUTED='#A7A7B0', ACC='#D4FF3A', ACCINK='#050507',
  TABON='#D4FF3A', TABBG='rgba(10,10,12,.88)', GLASS='rgba(29,29,36,.78)', SOLID='#16161B',
  VIOLET='#8B5CF6', LAV='#B9A2FF', SKY='#7CC4FF', CORAL='#FF8A65', ACCDEEP='#B8E61E', MUTED2='#8E8E98',
))

# ---- covers get a hairline outline (dark covers must not melt into the page)
_cover = gen.cover
def cover(v, size, radius, key='shapes', big=False):
    return _cover(v, size, radius, key, big).replace('overflow:hidden;background:', 'overflow:hidden;outline:1px solid rgba(255,255,255,.08);outline-offset:-1px;background:', 1)
gen.cover = cover

# ---------------------------------------------------------------- JS base (derived from gen.JS)
TRACKS = r'''const TR = [
      { t: 'Primeiro Verso', a: 'GNON PRO MUSIC', g: 'Pop', d: 168, ty: 'sun', bg: '#D4FF3A', fg: '#050507' },
      { t: 'Contramão', a: 'Rafa Lima', g: 'Trap', d: 176, ty: 'moon', bg: '#1D1D24', fg: '#D4FF3A' },
      { t: 'Madrugada', a: 'Rafa Lima', g: 'R&B', d: 205, ty: 'arch', bg: '#101014', fg: '#B9A2FF' },
      { t: 'Volta Pra Mim', a: 'Rafa Lima', g: 'Pagode', d: 189, ty: 'stripes', bg: '#FF8A65', fg: '#050507' },
      { t: 'Céu de Março', a: 'Rafa Lima', g: 'MPB', d: 214, ty: 'ring', bg: '#7CC4FF', fg: '#0A0A0C' },
      { t: 'Rua 7', a: 'Rafa Lima', g: 'Funk', d: 162, ty: 'bars', bg: '#F5F5F7', fg: '#050507' },
      { t: 'Noite de Neon', a: 'Duda Rocha feat. MC Tavin', g: 'Trap', d: 183, ty: 'dots', bg: '#8B5CF6', fg: '#D4FF3A' },
      { t: 'Túnel', a: 'Theo Prado', g: 'Eletrônica', d: 171, ty: 'twin', bg: '#050507', fg: '#7CC4FF', fg2: '#D4FF3A' },
      { t: 'Prisma', a: 'Nina Alves', g: 'Pop', d: 197, ty: 'sun', bg: '#B9A2FF', fg: '#050507' }
    ];'''

def base_js():
    js = gen.JS
    js, n = re.subn(r"const TR = \[.*?\n    \];", lambda m: TRACKS, js, count=1, flags=re.S); assert n == 1
    for a, b in [("((S.cur || 0) + 1) % 12", "((S.cur || 0) + 1) % 9"),
                 ("(cur + 11) % 12", "(cur + 8) % 9"), ("(cur + 1) % 12", "(cur + 1) % 9"),
                 ("const CH = ['Tudo', 'Minha voz', 'Feats', 'Seguindo'];", "const CH = ['Tudo', 'Seguindo', 'Explorar'];"),
                 ("const tiles = [0, 1, 2, 3, 4, 5].map", "const tiles = [1, 2, 0, 6, 7, 8].map"),
                 ("tintBg: mix(TR[cur].bg, BG, 0.55),", "tintBg: mix(TR[cur].bg, BG, 0.76),"),
                 ("miniBg: MODE === 'A' ? mix(TR[cur].bg, '#000000', 0.5) : '@GLASS@',", "miniBg: '#1D1D24',"),
                 ("sheetBg: MODE === 'A' ? mix(TR[cur].bg, BG, 0.8) : BG,", "sheetBg: mix(TR[cur].bg, BG, 0.86),"),
                 ("if (this._timer) clearInterval(this._timer);", "if (this._timer) clearInterval(this._timer);\n    if (this._gt) clearTimeout(this._gt);\n    if (this._tt) clearTimeout(this._tt);"),
                 ("      cur: view(cur),\n      feat: view(6),\n      official: view(0),\n      feats: list([3, 6, 7, 1, 4]),\n      hot: list([2, 8, 5, 11, 9]),\n      shelf: list([1, 3, 7, 4, 9]),\n      rows: list([0, 10, 5]),\n      tiles: tiles,\n      chips: chips,",
                  "      cur: view(cur),\n      official: view(0),\n      tiles: tiles,\n      chips: chips,"),
                 ("    return Object.assign({\n      cur: view(cur),", "    @EXTRA_CODE@\n    return Object.assign({\n      cur: view(cur),"),
                 ("      onMove: move, onLeave: leave, onScroll: scroll\n    }, tabs);", "      onMove: move, onLeave: leave, onScroll: scroll\n    }, tabs, EXTRA);")]:
        assert js.count(a) == 1, a[:60]
        js = js.replace(a, b)
    return js

# ---------------------------------------------------------------- shared markup
HEAD = gen.HEAD.replace('</style>',
  'input,textarea{font:inherit;color:inherit;-webkit-appearance:none;appearance:none}\n'
  'input::placeholder,textarea::placeholder{color:@MUTED2@;opacity:1}\n'
  'input:focus-visible,textarea:focus-visible{outline:2px solid @ACC@;outline-offset:2px}\n'
  'a{color:inherit;text-decoration:none;-webkit-tap-highlight-color:transparent;-webkit-touch-callout:none}\n'
  'a:focus-visible{outline:2px solid @ACC@;outline-offset:2px;border-radius:8px}\n'
  '</style>', 1)

TAB_HREF = {'home': 'AppInicio.dc.html', 'mic': 'AppCriar.dc.html', 'disc': 'AppBiblioteca.dc.html', 'user': 'AppPerfil.dc.html'}
TAB_LABEL = {'home': 'Início', 'mic': 'Criar', 'disc': 'Biblioteca', 'user': 'Perfil'}
ON = 'opacity:1;transform:scale(1);filter:blur(0px)'
OFF = 'opacity:0;transform:scale(.6);filter:blur(2px)'

def tab_link(tid, outl, fill, active):
    pos = 'position:absolute;top:0;left:0;'
    return ('<a class="press" href="' + TAB_HREF[tid] + '" aria-label="' + TAB_LABEL[tid] + '" aria-current="' + ('page' if active else 'false') + '" '
            'style="position:relative;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:4px;height:100%;min-height:44px;color:' + ('@TABON@' if active else '@MUTED@') + '">'
            '<span aria-hidden="true" style="position:relative;width:24px;height:24px;display:block">'
            '<svg viewBox="0 0 24 24" width="24" height="24" style="' + pos + (OFF if active else ON) + '">' + outl + '</svg>'
            '<svg viewBox="0 0 24 24" width="24" height="24" style="' + pos + (ON if active else OFF) + '">' + fill + '</svg></span>'
            '<span style="font:600 10.5px/1 @FONT@;letter-spacing:.01em">' + TAB_LABEL[tid] + '</span></a>')

def tabbar(active):
    inner = ''.join(tab_link(tid, o, f, tid == active) for tid, _l, o, f in TABS)
    return ('<nav class="dock glass" aria-label="Navegação principal" style="position:absolute;left:0;right:0;bottom:0;height:84px;box-sizing:border-box;background:@TABBG@;'
            '-webkit-backdrop-filter:blur(22px) saturate(1.5);backdrop-filter:blur(22px) saturate(1.5);box-shadow:0 -1px 0 @HAIR@;'
            'display:grid;grid-template-columns:repeat(4,minmax(0,1fr));padding:0 4px 28px;z-index:5">' + inner + '</nav>')

def dock_fade(h=150):
    return ('<div aria-hidden="true" style="position:absolute;left:0;right:0;bottom:0;height:' + str(h) + 'px;z-index:3;pointer-events:none;'
            'background:linear-gradient(180deg,rgba(10,10,12,0) 0%,rgba(10,10,12,.92) 62%,#0A0A0C 100%)"></div>')

def player_parts():
    mini = gen.miniplayer('A')
    sh = gen.sheet('A')
    a = '<button type="button" class="press" aria-label="Enviar em Feat" style="'
    assert sh.count(a) == 1
    sh = sh.replace(a, '<a class="press" href="AppFeat.dc.html" aria-label="Enviar em Feat" style="text-decoration:none;')
    assert sh.count('Enviar em Feat</button></div>') == 1
    sh = sh.replace('Enviar em Feat</button></div>', 'Enviar em Feat</a></div>')
    scrim = ('<div data-scrim onClick="{{ closeSheet }}" aria-hidden="true" style="position:absolute;top:0;left:0;width:390px;height:844px;background:#000;opacity:{{ scrimO }};'
             'pointer-events:{{ scrimPE }};transition:opacity 460ms cubic-bezier(.32,.72,0,1);z-index:10"></div>\n')
    return mini, scrim + sh

def page(body, active=None, player=True, extra_code='', lists=''):
    t = TOKN
    js = base_js().replace('@EXTRA_CODE@', extra_code)
    if lists:
        js = js.replace("      official: view(0),\n      tiles: tiles,", "      official: view(0),\n" + lists + "\n      tiles: tiles,", 1)
    html = HEAD + body
    if player:
        mini, sh = player_parts()
        html += mini
    if active:
        html += tabbar(active)
    html += '\n</div>\n'
    if player:
        html += sh
    html += '\n</div>\n</x-dc>\n'
    html += '<script type="text/x-dc" data-dc-script data-props=\'{"$preview":{"width":390,"height":844}}\'>' + js + '</script>\n</body>\n</html>\n'
    return gen.sub(html, t)

def heading(text, id_, size=22):
    return f'<h2 id="{id_}" style="margin:0;font:800 {size}px/1.1 @FONT@;letter-spacing:-.02em">{text}</h2>'

def chip_row(var='chips'):
    return ('<div class="nosb" style="display:flex;gap:2px;overflow-x:auto;min-width:0;padding:0 16px">'
            '<sc-for list="{{ ' + var + ' }}" as="ch" hint-placeholder-count="4"><button type="button" class="press" onClick="{{ ch.pick }}" aria-pressed="{{ ch.on }}" style="flex-shrink:0;height:44px;display:flex;align-items:center">'
            '<span style="height:34px;padding:0 14px;border-radius:17px;display:flex;align-items:center;font:600 13px/1 @FONT@;background:{{ ch.bg }};color:{{ ch.fg }};transition:background-color 200ms var(--ease-out),color 200ms var(--ease-out)">{{ ch.label }}</span></button></sc-for></div>')

# ================================================================ 1 · ENTRAR
def screen_entrar():
    fan = ''
    for var, (l, top, w, ang, k) in {'a': (74, 20, 88, -10, 1), 'b': (145, 4, 100, 0, 0), 'c': (228, 20, 88, 10, -1)}.items():
        v = {'a': 'cA', 'b': 'cB', 'c': 'cC'}[var]
        fan += ('<div style="position:absolute;left:' + str(l) + 'px;top:' + str(top) + 'px;transform:{{ fan' + var.upper() + ' }};box-shadow:0 14px 30px rgba(0,0,0,.55);border-radius:10px">'
                + cover(v, w, 10, 'shapes') + '</div>')
    return (
     '<div class="nosb" style="position:absolute;top:0;left:0;width:390px;height:844px;overflow-y:auto;overflow-x:hidden">'
     '<div style="position:relative;width:390px;padding:48px 0 24px;display:flex;flex-direction:column;gap:16px">'
     '<div class="rise" style="--d:0ms;display:flex;align-items:center;gap:8px;padding:0 24px"><span aria-hidden="true" style="width:8px;height:8px;border-radius:50%;background:@ACC@"></span>'
     '<span style="font:800 13px/1 @FONT@;letter-spacing:.2em">GNON PRO MUSIC</span></div>'
     '<div class="rise" aria-hidden="true" style="--d:40ms;position:relative;height:104px">' + fan + '</div>'
     '<header class="rise" style="--d:90ms;display:flex;flex-direction:column;gap:10px;padding:0 24px">'
     '<h1 style="margin:0;font:800 38px/.98 @FONT@;letter-spacing:-.035em;text-wrap:balance">Sua voz.<br>Suas músicas.<br><span style="color:@ACC@">Seus feats.</span></h1>'
     '<p style="margin:0;font:400 16px/1.4 @FONT@;color:@MUTED@;text-wrap:pretty">Crie músicas cantadas com a sua própria voz.</p></header>'
     '<form class="rise" style="--d:150ms;display:flex;flex-direction:column;gap:12px;padding:0 24px;margin:0" onSubmit="{{ noSubmit }}">'
     '<label style="display:flex;flex-direction:column;gap:6px;font:600 13px/1 @FONT@;color:@MUTED@">E-mail'
     '<input type="email" name="email" inputmode="email" autocomplete="email" autocapitalize="none" autocorrect="off" enterkeyhint="next" placeholder="voce@email.com" style="height:48px;border:0;border-radius:12px;background:@SURF@;padding:0 16px;font:500 16px/1 @FONT@;color:@FG@"></label>'
     '<label style="display:flex;flex-direction:column;gap:6px;font:600 13px/1 @FONT@;color:@MUTED@">Senha'
     '<input type="password" name="password" autocomplete="new-password" enterkeyhint="done" placeholder="Mínimo de 8 caracteres" style="height:48px;border:0;border-radius:12px;background:@SURF@;padding:0 16px;font:500 16px/1 @FONT@;color:@FG@"></label>'
     '<button type="button" role="checkbox" aria-checked="{{ consent }}" onClick="{{ consentToggle }}" class="press" style="display:flex;align-items:flex-start;gap:12px;text-align:left;padding:4px 0;min-height:44px">'
     '<span aria-hidden="true" style="position:relative;flex-shrink:0;width:24px;height:24px;margin-top:2px;border-radius:7px;background:{{ consentBg }};box-shadow:{{ consentRing }};transition:background-color 160ms var(--ease-out),box-shadow 160ms var(--ease-out)">'
     '<svg viewBox="0 0 24 24" width="24" height="24" fill="none" stroke="@ACCINK@" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" style="position:absolute;top:0;left:0;{{ consentFil }}"><path d="m6.5 12.5 3.6 3.6 7.4-8"/></svg></span>'
     '<span style="font:400 14px/1.4 @FONT@;color:@MUTED@;text-wrap:pretty">Autorizo usar minhas gravações para criar o meu modelo de voz. Posso apagar minha voz quando quiser.</span></button>'
     '<a class="press" href="AppInicio.dc.html" aria-disabled="{{ ctaAria }}" style="display:flex;align-items:center;justify-content:center;height:54px;border-radius:14px;background:@ACC@;color:@ACCINK@;font:800 16px/1 @FONT@;{{ ctaStyle }};transition:opacity 200ms var(--ease-out),transform 120ms var(--ease-out)">Criar conta</a>'
     '</form>'
     '<div class="rise" style="--d:210ms;display:flex;align-items:center;gap:12px;margin:0 24px;padding:12px 14px;border-radius:14px;background:@SURF@">'
     '<span aria-hidden="true" style="width:40px;height:40px;border-radius:50%;background:@ACC@;color:@ACCINK@;display:flex;align-items:center;justify-content:center;font:800 18px/1 @FONT@;flex-shrink:0">G</span>'
     '<span style="display:flex;flex-direction:column;gap:2px;min-width:0;flex:1"><span style="font:500 13px/1.2 @FONT@;color:@MUTED@">Você já começa seguindo</span>'
     '<span style="display:flex;align-items:center;gap:6px;font:700 15px/1.2 @FONT@">@gnonpromusic '
     '<svg role="img" aria-label="Perfil verificado" width="15" height="15" viewBox="0 0 24 24"><circle cx="12" cy="12" r="10" fill="@ACC@"/><path d="m7.5 12.5 3 3 6-6.5" fill="none" stroke="@ACCINK@" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg></span></span></div>'
     '<p class="rise" style="--d:250ms;margin:0;text-align:center;font:400 15px/1.2 @FONT@;color:@MUTED@">Já tem conta? <a href="AppInicio.dc.html" style="display:inline-flex;align-items:center;min-height:44px;padding:0 6px;font-weight:700;color:@ACC@">Entrar</a></p>'
     '</div></div>')

EXTRA_ENTRAR = r'''
    const consent = !!S.consent;
    const fan = (k, base) => 'translate3d(' + fx(-tx * 8 * k) + 'px,' + fx(Math.abs(tx) * -3) + 'px,0) rotate(' + fx(base + tx * 2.5 * k) + 'deg)';
    const EXTRA = {
      cA: view(6), cB: view(0), cC: view(4),
      fanA: fan(1, -10), fanB: fan(0.4, 0), fanC: fan(-1, 10),
      consent: consent ? 'true' : 'false',
      consentBg: consent ? '@ACC@' : 'transparent',
      consentRing: consent ? 'none' : 'inset 0 0 0 2px rgba(255,255,255,.35)',
      consentFil: swap(consent),
      consentToggle: () => this.setState({ consent: !consent }),
      ctaStyle: consent ? 'opacity:1;pointer-events:auto' : 'opacity:.4;pointer-events:none',
      ctaAria: consent ? 'false' : 'true',
      noSubmit: (e) => { if (e && e.preventDefault) e.preventDefault(); }
    };'''

# ================================================================ 2 · INÍCIO
def screen_inicio():
    s = gen.screen_A()
    a = '<button type="button" class="press" aria-label="Seu perfil" style="'
    assert s.count(a) == 1
    s = s.replace(a, '<a class="press" href="AppPerfil.dc.html" aria-label="Seu perfil" style="text-decoration:none;')
    assert s.count('flex-shrink:0">G</button>') == 1
    s = s.replace('flex-shrink:0">G</button>', 'flex-shrink:0;background:@LAV@;color:@ACCINK@">RL</a>')
    b = '<button type="button" class="press" style="height:44px;padding:0 16px;border-radius:22px;background:@ACC@;color:@ACCINK@;font:700 14px/1 @FONT@;flex-shrink:0">Criar faixa</button>'
    assert s.count(b) == 1
    s = s.replace(b, '<a class="press" href="AppCriar.dc.html" style="display:flex;align-items:center;height:44px;padding:0 16px;border-radius:22px;background:@ACC@;color:@ACCINK@;font:700 14px/1 @FONT@;flex-shrink:0">Criar faixa</a>')
    s = s.replace('Feats para você', 'Feats para você').replace('Em alta na comunidade', 'Em alta na comunidade')
    # header avatar: background declared twice -> keep the later (lavender) by removing accent bg
    s = s.replace('border-radius:50%;background:@ACC@;color:@ACCINK@;font:800 18px/1 @FONT@;display:flex;align-items:center;justify-content:center;flex-shrink:0;background:@LAV@', 'border-radius:50%;font:800 17px/1 @FONT@;display:flex;align-items:center;justify-content:center;flex-shrink:0;background:@LAV@')
    return s

LISTS_INICIO = "      feats: list([6, 2, 7, 8]),\n      hot: list([8, 7, 6, 5, 4]),"

# ================================================================ 3 · CRIAR (Estúdio)
def screen_criar():
    return (
     '<div class="nosb" style="position:absolute;top:0;left:0;width:390px;height:844px;overflow-y:auto;overflow-x:hidden">'
     '<div style="position:relative;width:390px;padding:56px 0 230px;display:flex;flex-direction:column;gap:26px">'
     '<header class="rise" style="--d:0ms;display:flex;flex-direction:column;gap:6px;padding:0 20px">'
     '<h1 style="margin:0;font:800 34px/1.05 @FONT@;letter-spacing:-.03em">Estúdio</h1>'
     '<p style="margin:0;font:400 15px/1.4 @FONT@;color:@MUTED@">Crie uma faixa cantada com a sua voz.</p></header>'
     '<section class="rise" aria-label="Sua voz" style="--d:50ms;padding:0 20px"><div style="display:flex;align-items:center;gap:12px;padding:14px;border-radius:14px;background:@SURF@">'
     '<span aria-hidden="true" style="width:44px;height:44px;border-radius:50%;background:@ACC@;color:@ACCINK@;display:flex;align-items:center;justify-content:center;flex-shrink:0">' + svg_line('mic', 22) + '</span>'
     '<span style="display:flex;flex-direction:column;gap:2px;min-width:0;flex:1"><span style="font:700 15px/1.2 @FONT@">Sua voz está pronta</span>'
     '<span style="font:400 13px/1.3 @FONT@;color:@MUTED@">Modelo treinado com as suas gravações</span></span></div></section>'
     # lyrics
     '<section class="rise" aria-labelledby="letra" style="--d:100ms;display:flex;flex-direction:column;gap:6px;padding:0 20px">'
     '<div style="display:flex;align-items:center;justify-content:space-between">' + heading('Letra', 'letra', 20) +
     '<button type="button" class="press" onClick="{{ helpLyrics }}" style="height:44px;padding:0 4px 0 12px;font:700 14px/1 @FONT@;color:@ACC@">Me ajude com a letra</button></div>'
     '<textarea aria-labelledby="letra" rows="5" spellcheck="false" value="{{ lyrics }}" onInput="{{ onLyrics }}" onChange="{{ onLyrics }}" style="width:100%;box-sizing:border-box;border:0;border-radius:14px;background:@SURF@;padding:14px 16px;font:500 16px/1.5 @FONT@;color:@FG@;resize:none"></textarea></section>'
     # style chips
     '<section class="rise" aria-labelledby="estilo" style="--d:150ms;display:flex;flex-direction:column;gap:6px">'
     '<div style="padding:0 20px">' + heading('Estilo', 'estilo', 20) + '</div>'
     '<div style="display:flex;flex-wrap:wrap;gap:0 2px;padding:0 14px"><sc-for list="{{ styles }}" as="ch" hint-placeholder-count="8">'
     '<button type="button" class="press" onClick="{{ ch.pick }}" aria-pressed="{{ ch.on }}" style="height:44px;display:flex;align-items:center;padding:0 3px"><span style="height:36px;padding:0 16px;border-radius:18px;display:flex;align-items:center;font:600 14px/1 @FONT@;background:{{ ch.bg }};color:{{ ch.fg }};transition:background-color 200ms var(--ease-out),color 200ms var(--ease-out)">{{ ch.label }}</span></button></sc-for></div></section>'
     # visibility
     '<section class="rise" aria-labelledby="quem" style="--d:200ms;display:flex;flex-direction:column;gap:10px;padding:0 20px">' + heading('Quem pode ouvir', 'quem', 20) +
     '<div role="radiogroup" aria-labelledby="quem" style="display:flex;flex-direction:column;gap:8px"><sc-for list="{{ vis }}" as="v" hint-placeholder-count="3">'
     '<button type="button" role="radio" aria-checked="{{ v.on }}" class="press" onClick="{{ v.pick }}" style="display:flex;align-items:center;gap:14px;min-height:60px;padding:0 16px;border-radius:14px;background:@SURF@;text-align:left;box-shadow:{{ v.ring }};transition:box-shadow 160ms var(--ease-out),transform 120ms var(--ease-out)">'
     '<span aria-hidden="true" style="width:22px;height:22px;border-radius:50%;flex-shrink:0;box-shadow:{{ v.dotRing }};display:flex;align-items:center;justify-content:center"><span style="width:12px;height:12px;border-radius:50%;background:@ACC@;opacity:{{ v.dotO }};transform:scale({{ v.dotS }});transition:opacity 160ms var(--ease-out),transform 160ms var(--ease-out)"></span></span>'
     '<span style="display:flex;flex-direction:column;gap:2px"><span style="font:700 15px/1.2 @FONT@">{{ v.t }}</span><span style="font:400 13px/1.2 @FONT@;color:@MUTED@">{{ v.s }}</span></span></button></sc-for></div>'
     '<p style="margin:2px 0 0;font:400 13px/1.4 @FONT@;color:@MUTED@;text-wrap:pretty">Tudo nasce privado. Dá para publicar depois, na Biblioteca.</p></section>'
     '</div></div>'
     + dock_fade(190) +
     '<div class="dock" style="position:absolute;left:16px;right:16px;bottom:100px;z-index:4">'
     '<sc-if value="{{ genBtn }}" hint-placeholder-val="{{ true }}"><button type="button" class="press" onClick="{{ startGen }}" aria-busy="{{ genBusy }}" style="position:relative;display:flex;align-items:center;justify-content:center;width:100%;height:54px;border-radius:14px;background:@ACC@;color:@ACCINK@;overflow:hidden;font:800 16px/1 @FONT@">'
     '<span aria-hidden="true" style="position:absolute;top:0;left:0;right:0;bottom:0;background:@ACCDEEP@;transform-origin:0 50%;{{ genFill }}"></span>'
     '<span style="position:relative">{{ genLabel }}</span></button></sc-if>'
     '<sc-if value="{{ genDone }}" hint-placeholder-val="{{ false }}"><a class="press" href="AppBiblioteca.dc.html" style="display:flex;align-items:center;justify-content:center;gap:8px;width:100%;height:54px;border-radius:14px;background:@ACC@;color:@ACCINK@;font:800 16px/1 @FONT@">Faixa criada. Ver na Biblioteca</a></sc-if>'
     '</div>')

EXTRA_CRIAR = r'''
    const sty = S.sty === undefined ? 0 : S.sty;
    const vi = S.vi === undefined ? 0 : S.vi;
    const gen = S.gen || 0;
    const LY = [
      'Acordei com a cidade cantando\nCada esquina virou refrão\nSe a noite é nossa, eu tô chegando\nCom a minha voz na contramão',
      'Luz de neon na calçada molhada\nTua voz me chama, eu respondo\nNão tem mais pressa, nem estrada\nSó o refrão girando no fundo',
      'Domingo cedo, a rua vazia\nUm violão e a vontade de ficar\nO que eu não disse virou melodia\nE a minha voz sabe onde chegar'
    ];
    const lyrics = S.lyrics === undefined ? LY[0] : S.lyrics;
    const STY = ['Trap', 'Funk', 'Sertanejo', 'Pagode', 'Pop', 'MPB', 'Rock', 'Gospel'];
    const VIS = [{ t: 'Privada', s: 'Só você' }, { t: 'Feats', s: 'Quem você escolher' }, { t: 'Pública', s: 'No seu perfil' }];
    const EXTRA = {
      lyrics: lyrics,
      onLyrics: (e) => this.setState({ lyrics: e.target.value }),
      helpLyrics: () => { const n = ((S.ly || 0) + 1) % LY.length; this.setState({ ly: n, lyrics: LY[n] }); },
      styles: STY.map((label, i) => ({ label: label, on: sty === i ? 'true' : 'false', bg: sty === i ? '@ACC@' : '@SURF2@', fg: sty === i ? '@ACCINK@' : '@FG@', pick: () => this.setState({ sty: i }) })),
      vis: VIS.map((v, i) => ({ t: v.t, s: v.s, on: vi === i ? 'true' : 'false',
        ring: vi === i ? '0 0 0 2px @ACC@' : '0 0 0 1px @HAIR@',
        dotRing: vi === i ? 'inset 0 0 0 2px @ACC@' : 'inset 0 0 0 2px rgba(255,255,255,.35)',
        dotO: vi === i ? 1 : 0, dotS: vi === i ? 1 : 0.4, pick: () => this.setState({ vi: i }) })),
      genBtn: gen < 2, genDone: gen === 2, genBusy: gen === 1 ? 'true' : 'false',
      genLabel: gen === 1 ? 'Gerando com a sua voz…' : 'Gerar música',
      genFill: gen === 1 ? 'transform:scaleX(1);transition:transform 2200ms linear' : 'transform:scaleX(0);transition:none',
      startGen: () => { if (gen !== 0) return; this.setState({ gen: 1 }); this._gt = setTimeout(() => this.setState({ gen: 2 }), 2200); }
    };'''

# ================================================================ 4 · BIBLIOTECA
def screen_biblioteca():
    row = ('<article class="rise" style="--d:{{ r.d }}ms;display:flex;flex-direction:column;gap:2px;padding:0 0 4px;border-bottom:1px solid @HAIR@">'
           '<button type="button" class="press" onClick="{{ r.play }}" style="display:flex;align-items:center;gap:12px;width:100%;padding:8px 0;text-align:left;min-width:0">'
           + cover('r', 56, 6, 'shapes') +
           '<span style="display:flex;flex-direction:column;gap:3px;min-width:0;flex:1"><span style="display:flex;align-items:center;gap:8px;min-width:0">'
           '<span class="ell" style="font:700 16px/1.2 @FONT@;color:{{ r.titleC }}">{{ r.t }}</span>'
           '<sc-if value="{{ r.isNew }}" hint-placeholder-val="{{ false }}"><span style="flex-shrink:0;height:18px;padding:0 6px;border-radius:5px;background:@ACC@;color:@ACCINK@;font:800 10px/18px @FONT@;letter-spacing:.06em">NOVA</span></sc-if></span>'
           '<span class="ell" style="font:500 13px/1.2 @FONT@;color:@MUTED@">{{ r.status }} · {{ r.g }}</span></span>'
           '<span aria-hidden="true" style="width:44px;height:44px;border-radius:50%;background:@SURF2@;display:flex;align-items:center;justify-content:center;flex-shrink:0">' + svg_fill('play', 16) + '</span></button>'
           '<sc-if value="{{ r.canPub }}" hint-placeholder-val="{{ false }}"><div style="display:flex;gap:8px;padding:0 0 10px 68px">'
           '<button type="button" class="press" onClick="{{ r.pub }}" style="height:44px;padding:0 14px;border-radius:22px;background:@ACC@;color:@ACCINK@;font:700 13px/1 @FONT@">Publicar no perfil</button>'
           '<a class="press" href="AppFeat.dc.html" style="display:flex;align-items:center;height:44px;padding:0 14px;border-radius:22px;background:@SURF2@;font:700 13px/1 @FONT@">Enviar em Feat</a></div></sc-if>'
           '</article>')
    return (
     '<div class="nosb" onScroll="{{ onScroll }}" style="position:absolute;top:0;left:0;width:390px;height:844px;overflow-y:auto;overflow-x:hidden">'
     '<div style="position:relative;width:390px;padding:56px 0 230px;display:flex;flex-direction:column;gap:14px">'
     '<header class="rise" style="--d:0ms;display:flex;flex-direction:column;gap:6px;padding:0 20px">'
     '<h1 style="margin:0;font:800 34px/1.05 @FONT@;letter-spacing:-.03em">Biblioteca</h1>'
     '<p style="margin:0;font:400 15px/1.4 @FONT@;color:@MUTED@;text-wrap:pretty">Tudo nasce privado. Só vai para o seu perfil o que você publicar.</p></header>'
     '<div class="rise" style="--d:40ms;margin:0 -4px">' + chip_row('chips') + '</div>'
     '<section aria-label="Suas faixas" style="display:flex;flex-direction:column;padding:0 20px">'
     '<sc-for list="{{ rows }}" as="r" hint-placeholder-count="5">' + row + '</sc-for>'
     '<sc-if value="{{ empty }}" hint-placeholder-val="{{ false }}"><p style="margin:24px 0 0;text-align:center;font:500 15px/1.4 @FONT@;color:@MUTED@">Nenhuma faixa aqui ainda.</p></sc-if>'
     '</section></div></div>'
     '<div role="status" aria-live="polite" style="position:absolute;left:0;right:0;bottom:164px;display:flex;justify-content:center;z-index:6;pointer-events:none">'
     '<span style="height:40px;padding:0 16px;border-radius:20px;background:@FG@;color:@BG@;display:flex;align-items:center;font:700 14px/1 @FONT@;opacity:{{ toastO }};transform:{{ toastT }};transition:opacity 200ms var(--ease-out),transform 200ms var(--ease-out)">{{ toast }}</span></div>'
     )

EXTRA_BIBLIOTECA = r'''
    const flt = S.flt || 0;
    const st = S.st || { 1: 'priv', 2: 'feat', 3: 'priv', 4: 'pub', 5: 'pub' };
    const toast = S.toast || '';
    const LBL = { priv: 'Privada', feat: 'Em feat com 2 pessoas', pub: 'Pública' };
    const KIND = [null, 'priv', 'feat', 'pub'];
    const rowsAll = [1, 2, 3, 4, 5].map((i, k) => Object.assign(view(i), {
      d: 60 + k * 40, status: LBL[st[i]], kind: st[i], isNew: i === 1, canPub: st[i] === 'priv',
      pub: () => {
        const n = Object.assign({}, st); n[i] = 'pub';
        if (this._tt) clearTimeout(this._tt);
        this.setState({ st: n, toast: 'Publicada no seu perfil' });
        this._tt = setTimeout(() => this.setState({ toast: '' }), 2200);
      }
    }));
    const rows = rowsAll.filter((r) => flt === 0 || r.kind === KIND[flt]);
    const FL = ['Todas', 'Privadas', 'Em feat', 'Públicas'];
    const EXTRA = {
      rows: rows, empty: rows.length === 0,
      chips: FL.map((label, i) => ({ label: label, on: flt === i ? 'true' : 'false', bg: flt === i ? '@ACC@' : '@SURF2@', fg: flt === i ? '@ACCINK@' : '@FG@', pick: () => this.setState({ flt: i }) })),
      toast: toast || ' ', toastO: toast ? 1 : 0, toastT: toast ? 'translateY(0px)' : 'translateY(8px)'
    };'''

# ================================================================ 5 · FEAT
def screen_feat():
    return (
     '<div class="nosb" style="position:absolute;top:0;left:0;width:390px;height:844px;overflow-y:auto;overflow-x:hidden">'
     '<div style="position:relative;width:390px;padding:48px 0 170px;display:flex;flex-direction:column;gap:22px">'
     '<header class="rise" style="--d:0ms;display:flex;align-items:center;justify-content:space-between;padding:0 8px">'
     '<a class="press" href="AppBiblioteca.dc.html" aria-label="Fechar e voltar à Biblioteca" style="width:44px;height:44px;display:flex;align-items:center;justify-content:center">' + svg_line('down', 24, '2').replace('<svg ', '<svg style="transform:rotate(90deg)" ', 1) + '</a>'
     '<h1 style="margin:0;font:700 17px/1 @FONT@">Enviar em Feat</h1><span aria-hidden="true" style="width:44px"></span></header>'
     '<section class="rise" style="--d:40ms;display:flex;flex-direction:column;gap:14px;padding:0 20px">'
     '<div style="display:flex;align-items:center;gap:14px">' + cover('trk', 72, 8, 'shapes') +
     '<span style="display:flex;flex-direction:column;gap:3px;min-width:0"><span class="ell" style="font:800 20px/1.15 @FONT@;letter-spacing:-.02em">{{ trk.t }}</span>'
     '<span style="font:500 14px/1.2 @FONT@;color:@MUTED@">Privada · {{ trk.g }}</span></span></div>'
     '<p style="margin:0;font:400 14px/1.45 @FONT@;color:@MUTED@;text-wrap:pretty">A faixa continua privada. Só os feats que você marcar vão poder ouvir.</p></section>'
     '<section class="rise" aria-labelledby="seus-feats" style="--d:90ms;display:flex;flex-direction:column;gap:4px;padding:0 20px">'
     '<div style="display:flex;align-items:baseline;justify-content:space-between">' + heading('Seus feats', 'seus-feats', 20) +
     '<span role="status" aria-live="polite" style="font:600 13px/1 @FONT@;color:@MUTED@">{{ countLabel }}</span></div>'
     '<div style="display:flex;flex-direction:column"><sc-for list="{{ feats }}" as="f" hint-placeholder-count="4">'
     '<button type="button" role="checkbox" aria-checked="{{ f.on }}" class="press" onClick="{{ f.pick }}" style="display:flex;align-items:center;gap:12px;min-height:64px;text-align:left;border-bottom:1px solid @HAIR@">'
     '<span aria-hidden="true" style="width:44px;height:44px;border-radius:50%;flex-shrink:0;display:flex;align-items:center;justify-content:center;font:800 15px/1 @FONT@;background:{{ f.bg }};color:{{ f.fg }}">{{ f.i }}</span>'
     '<span style="display:flex;flex-direction:column;gap:2px;min-width:0;flex:1"><span style="font:700 16px/1.2 @FONT@">{{ f.n }}</span><span style="font:400 13px/1.2 @FONT@;color:@MUTED@">{{ f.h }}</span></span>'
     '<span aria-hidden="true" style="position:relative;width:24px;height:24px;border-radius:7px;flex-shrink:0;background:{{ f.boxBg }};box-shadow:{{ f.boxRing }};transition:background-color 160ms var(--ease-out),box-shadow 160ms var(--ease-out)">'
     '<svg viewBox="0 0 24 24" width="24" height="24" fill="none" stroke="@ACCINK@" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" style="position:absolute;top:0;left:0;{{ f.check }}"><path d="m6.5 12.5 3.6 3.6 7.4-8"/></svg></span></button></sc-for></div></section>'
     '<section class="rise" aria-labelledby="pode" style="--d:140ms;display:flex;flex-direction:column;gap:10px;padding:0 20px">' + heading('O que eles podem fazer', 'pode', 20) +
     '<div role="radiogroup" aria-labelledby="pode" style="display:flex;flex-direction:column;gap:8px"><sc-for list="{{ modes }}" as="m" hint-placeholder-count="2">'
     '<button type="button" role="radio" aria-checked="{{ m.on }}" class="press" onClick="{{ m.pick }}" style="display:flex;align-items:center;gap:14px;min-height:68px;padding:10px 16px;border-radius:14px;background:@SURF@;text-align:left;box-shadow:{{ m.ring }};transition:box-shadow 160ms var(--ease-out),transform 120ms var(--ease-out)">'
     '<span aria-hidden="true" style="width:22px;height:22px;border-radius:50%;flex-shrink:0;box-shadow:{{ m.dotRing }};display:flex;align-items:center;justify-content:center"><span style="width:12px;height:12px;border-radius:50%;background:@ACC@;opacity:{{ m.dotO }};transform:scale({{ m.dotS }});transition:opacity 160ms var(--ease-out),transform 160ms var(--ease-out)"></span></span>'
     '<span style="display:flex;flex-direction:column;gap:3px"><span style="font:700 15px/1.2 @FONT@">{{ m.t }}</span><span style="font:400 13px/1.3 @FONT@;color:@MUTED@;text-wrap:pretty">{{ m.s }}</span></span></button></sc-for></div></section>'
     '</div></div>'
     + dock_fade(150) +
     '<div class="dock" style="position:absolute;left:16px;right:16px;bottom:36px;z-index:4">'
     '<sc-if value="{{ notSent }}" hint-placeholder-val="{{ true }}"><button type="button" class="press" onClick="{{ send }}" aria-disabled="{{ ctaOff }}" style="display:flex;align-items:center;justify-content:center;width:100%;height:54px;border-radius:14px;background:@ACC@;color:@ACCINK@;font:800 16px/1 @FONT@;opacity:{{ ctaO }};transition:opacity 200ms var(--ease-out),transform 120ms var(--ease-out)">{{ ctaLabel }}</button></sc-if>'
     '<sc-if value="{{ sent }}" hint-placeholder-val="{{ false }}"><a class="press" href="AppBiblioteca.dc.html" style="display:flex;align-items:center;justify-content:center;width:100%;height:54px;border-radius:14px;background:@ACC@;color:@ACCINK@;font:800 16px/1 @FONT@">{{ sentLabel }}</a></sc-if></div>')

EXTRA_FEAT = r'''
    const sel = S.sel || { 0: true, 1: true };
    const mode = S.mode || 0;
    const sent = !!S.sent;
    const FE = [
      { n: 'Duda Rocha', h: '@dudarocha', i: 'DR', bg: '@VIOLET@', fg: '#F5F5F7' },
      { n: 'MC Tavin', h: '@mctavin', i: 'MT', bg: '@LAV@', fg: '#050507' },
      { n: 'Bia Nunes', h: '@bianunes', i: 'BN', bg: '@SKY@', fg: '#050507' },
      { n: 'Kauê Martins', h: '@kauemartins', i: 'KM', bg: '@CORAL@', fg: '#050507' }
    ];
    const count = FE.filter((f, k) => sel[k]).length;
    const MO = [{ t: 'Só ouvir', s: 'Eles escutam, mas não alteram a faixa.' }, { t: 'Ouvir e cantar junto', s: 'Eles podem adicionar a voz deles na faixa.' }];
    const EXTRA = {
      trk: view(1),
      countLabel: count + (count === 1 ? ' selecionado' : ' selecionados'),
      feats: FE.map((f, k) => { const on = !!sel[k]; return Object.assign({}, f, {
        on: on ? 'true' : 'false', boxBg: on ? '@ACC@' : 'transparent', boxRing: on ? 'none' : 'inset 0 0 0 2px rgba(255,255,255,.35)', check: swap(on),
        pick: () => { const n = Object.assign({}, sel); n[k] = !on; this.setState({ sel: n }); } }); }),
      modes: MO.map((m, i) => ({ t: m.t, s: m.s, on: mode === i ? 'true' : 'false',
        ring: mode === i ? '0 0 0 2px @ACC@' : '0 0 0 1px @HAIR@',
        dotRing: mode === i ? 'inset 0 0 0 2px @ACC@' : 'inset 0 0 0 2px rgba(255,255,255,.35)',
        dotO: mode === i ? 1 : 0, dotS: mode === i ? 1 : 0.4, pick: () => this.setState({ mode: i }) })),
      notSent: !sent, sent: sent,
      ctaOff: count === 0 ? 'true' : 'false', ctaO: count === 0 ? 0.4 : 1,
      ctaLabel: count === 0 ? 'Escolha ao menos um feat' : 'Enviar para ' + count + (count === 1 ? ' feat' : ' feats'),
      sentLabel: 'Enviado para ' + count + (count === 1 ? ' feat' : ' feats') + '. Voltar à Biblioteca',
      send: () => { if (count > 0) this.setState({ sent: true }); }
    };'''

# ================================================================ 6 · PERFIL
def screen_perfil():
    row = ('<button type="button" class="press" onClick="{{ r.play }}" style="display:flex;align-items:center;gap:12px;width:100%;padding:8px 0;text-align:left;min-width:0;border-bottom:1px solid @HAIR@">'
           + cover('r', 56, 6, 'shapes') +
           '<span style="display:flex;flex-direction:column;gap:3px;min-width:0;flex:1"><span class="ell" style="font:700 16px/1.2 @FONT@;color:{{ r.titleC }}">{{ r.t }}</span>'
           '<span class="ell" style="font:500 13px/1.2 @FONT@;color:@MUTED@">Pública · {{ r.g }}</span></span>'
           '<span aria-hidden="true" style="width:44px;height:44px;border-radius:50%;background:@SURF2@;display:flex;align-items:center;justify-content:center;flex-shrink:0">' + svg_fill('play', 16) + '</span></button>')
    stat = ('<div style="display:flex;flex-direction:column;align-items:center;gap:3px"><span class="mono" style="font:800 20px/1 @FONT@">@V@</span>'
            '<span style="font:500 13px/1 @FONT@;color:@MUTED@">@L@</span></div>')
    return (
     '<div class="nosb" onScroll="{{ onScroll }}" style="position:absolute;top:0;left:0;width:390px;height:844px;overflow-y:auto;overflow-x:hidden">'
     '<div style="position:relative;width:390px;padding:56px 0 230px;display:flex;flex-direction:column;gap:22px">'
     '<header class="rise" style="--d:0ms;display:flex;flex-direction:column;gap:16px;padding:0 20px">'
     '<span style="font:700 15px/1 @FONT@;color:@MUTED@">@rafalima</span>'
     '<div style="display:flex;align-items:center;gap:20px">'
     '<span aria-hidden="true" style="width:88px;height:88px;border-radius:50%;background:@LAV@;color:@ACCINK@;display:flex;align-items:center;justify-content:center;font:800 30px/1 @FONT@;flex-shrink:0">RL</span>'
     '<div style="display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px;flex:1">'
     + stat.replace('@V@', '12').replace('@L@', 'Seguindo') + stat.replace('@V@', '{{ followers }}').replace('@L@', 'Seguidores') + stat.replace('@V@', '4').replace('@L@', 'Feats') +
     '</div></div>'
     '<div style="display:flex;flex-direction:column;gap:4px"><h1 style="margin:0;font:800 22px/1.1 @FONT@;letter-spacing:-.02em">Rafa Lima</h1>'
     '<p style="margin:0;font:400 15px/1.4 @FONT@;color:@MUTED@;text-wrap:pretty">Cantando as minhas próprias letras, com a minha própria voz.</p></div>'
     '<div style="display:flex;gap:8px">'
     '<button type="button" class="press" onClick="{{ primary }}" aria-pressed="{{ primaryPressed }}" style="flex:1;height:48px;border-radius:24px;background:{{ primaryBg }};color:{{ primaryFg }};font:700 14px/1 @FONT@;transition:background-color 200ms var(--ease-out),color 200ms var(--ease-out),transform 120ms var(--ease-out)">{{ primaryLabel }}</button>'
     '<button type="button" class="press" onClick="{{ toggleVisitor }}" aria-pressed="{{ visitorOn }}" style="flex:1;height:48px;border-radius:24px;background:@SURF2@;color:@FG@;font:700 14px/1 @FONT@">{{ visitorLabel }}</button></div></header>'
     '<sc-if value="{{ owner }}" hint-placeholder-val="{{ true }}"><div class="rise" style="--d:60ms;display:flex;align-items:flex-start;gap:12px;margin:0 20px;padding:14px;border-radius:14px;background:@SURF@">'
     '<span aria-hidden="true" style="flex-shrink:0;color:@MUTED@;margin-top:1px">' + svg_line('lock', 20) + '</span>'
     '<p style="margin:0;font:400 14px/1.45 @FONT@;color:@MUTED@;text-wrap:pretty">{{ hiddenLabel }} Só você vê este aviso.</p></div></sc-if>'
     '<section class="rise" aria-labelledby="pub" style="--d:100ms;display:flex;flex-direction:column;gap:6px;padding:0 20px">' + heading('Faixas públicas', 'pub', 20) +
     '<div style="display:flex;flex-direction:column"><sc-for list="{{ pubRows }}" as="r" hint-placeholder-count="2">' + row + '</sc-for></div>'
     '<sc-if value="{{ owner }}" hint-placeholder-val="{{ true }}"><a class="press" href="AppBiblioteca.dc.html" style="display:flex;align-items:center;gap:6px;min-height:44px;font:700 14px/1 @FONT@;color:@ACC@">Publicar mais da Biblioteca</a></sc-if>'
     '</section></div></div>')

EXTRA_PERFIL = r'''
    const st = S.st || { 1: 'priv', 2: 'feat', 3: 'priv', 4: 'pub', 5: 'pub' };
    const pubIds = [4, 5, 1, 2, 3].filter((i) => st[i] === 'pub');
    const hidden = 5 - pubIds.length;
    const visitor = !!S.visitor;
    const follow = !!S.follow;
    const EXTRA = {
      owner: !visitor, followers: follow ? '9' : '8',
      pubRows: pubIds.map(view), hiddenLabel: hidden === 1 ? '1 faixa privada ou em feat não aparece aqui.' : hidden + ' faixas privadas ou em feat não aparecem aqui.',
      visitorOn: visitor ? 'true' : 'false',
      visitorLabel: visitor ? 'Voltar ao meu perfil' : 'Ver como visitante',
      toggleVisitor: () => this.setState({ visitor: !visitor, follow: false }),
      primaryLabel: visitor ? (follow ? 'Seguindo' : 'Seguir') : 'Editar perfil',
      primaryBg: visitor && !follow ? '@ACC@' : '@SURF2@',
      primaryFg: visitor && !follow ? '@ACCINK@' : '@FG@',
      primaryPressed: visitor ? (follow ? 'true' : 'false') : 'false',
      primary: () => { if (visitor) this.setState({ follow: !follow }); }
    };'''

# the lock icon used by the profile notice
ICON['lock'] = '<rect x="5" y="10.5" width="14" height="10" rx="2.4"/><path d="M8 10.5V8a4 4 0 0 1 8 0v2.5"/>'

SCREENS = [
 ('AppEntrar',     lambda: page(screen_entrar(), None, False, EXTRA_ENTRAR)),
 ('AppInicio',     lambda: page(screen_inicio(), 'home', True, 'const EXTRA = {};', LISTS_INICIO)),
 ('AppCriar',      lambda: page(screen_criar(), 'mic', False, EXTRA_CRIAR)),
 ('AppBiblioteca', lambda: page(screen_biblioteca(), 'disc', True, EXTRA_BIBLIOTECA)),
 ('AppFeat',       lambda: page(screen_feat(), None, False, EXTRA_FEAT)),
 ('AppPerfil',     lambda: page(screen_perfil(), 'user', True, EXTRA_PERFIL)),
]

TITLES = {'AppEntrar': 'Entrar', 'AppInicio': 'Início', 'AppCriar': 'Estúdio', 'AppBiblioteca': 'Biblioteca', 'AppFeat': 'Enviar em Feat', 'AppPerfil': 'Perfil'}

if __name__ == '__main__':
    for name, fn in SCREENS:
        html = fn().replace('<title>GNON PRO MUSIC</title>', '<title>GNON PRO MUSIC — ' + TITLES[name] + '</title>')
        path = os.path.join(OUT, name + '.dc.html')
        open(path, 'w', encoding='utf-8').write(html)
        print(path, len(html))
    # Option A on the "opções" page = the same Início screen
    html = SCREENS[1][1]().replace('<title>GNON PRO MUSIC</title>', '<title>Opção A — Noite</title>')
    open(os.path.join(OUT, 'OpcaoA.dc.html'), 'w', encoding='utf-8').write(html)
    print('OpcaoA', len(html))
