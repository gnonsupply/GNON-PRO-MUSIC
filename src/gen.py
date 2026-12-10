#!/usr/bin/env python3
"""Generates OpcaoA/B/C.dc.html (GNON PRO MUSIC, Início) from shared pieces.
A = Noite (escuro, denso) · B = Editorial (escuro) · C = Editorial claro.
Flat graphic covers (CSS only), SVG icons, spring/gesture motion from the Emil skills."""
import os, re

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'project')

TOK = {
 'A': dict(
   MODE='A', TITLE='Opção A — Noite', BG='#0E0D0B', SURF='rgba(255,255,255,.07)', SURF2='rgba(255,255,255,.12)',
   FG='#F4F1EA', MUTED='#A29C90', ACC='#E9C46A', ACCINK='#1B1205', HAIR='rgba(255,255,255,.10)', TRACK='rgba(255,255,255,.22)',
   TABON='#F4F1EA', TABBG='rgba(14,13,11,.88)', GLASS='rgba(30,28,24,.78)', SOLID='#1A1814',
   FONT="Figtree,system-ui,sans-serif",
   FONTLINK='https://fonts.googleapis.com/css2?family=Figtree:wght@400;500;600;700;800&amp;display=swap',
   SHADOW='rgba(0,0,0,.5)', SHEETLINE='rgba(255,255,255,.10)', DOCKTOP='rgba(14,13,11,.0)'),
 'B': dict(
   MODE='B', TITLE='Opção B — Editorial', BG='#0B0B0D', SURF='#17171B', SURF2='#232329',
   FG='#F5F5F7', MUTED='#9A9AA2', ACC='#FF6B4A', ACCINK='#1A0A05', HAIR='rgba(255,255,255,.10)', TRACK='rgba(255,255,255,.22)',
   TABON='#FF6B4A', TABBG='rgba(28,28,32,.74)', GLASS='rgba(32,32,37,.74)', SOLID='#1C1C20',
   FONT="-apple-system,BlinkMacSystemFont,'SF Pro Display',Inter,system-ui,sans-serif",
   FONTLINK='https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&amp;display=swap',
   SHADOW='rgba(0,0,0,.38)', SHEETLINE='rgba(255,255,255,.10)', DOCKTOP='rgba(11,11,13,.0)'),
 'C': dict(
   MODE='C', TITLE='Opção C — Editorial claro', BG='#FAF8F4', SURF='#EFEBE4', SURF2='#E4DFD6',
   FG='#141414', MUTED='#6B665E', ACC='#D63F26', ACCINK='#FFFFFF', HAIR='rgba(0,0,0,.10)', TRACK='rgba(0,0,0,.16)',
   TABON='#D63F26', TABBG='rgba(250,248,244,.78)', GLASS='rgba(250,248,244,.78)', SOLID='#F4F1EB',
   FONT="-apple-system,BlinkMacSystemFont,'SF Pro Display',Inter,system-ui,sans-serif",
   FONTLINK='https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&amp;display=swap',
   SHADOW='rgba(0,0,0,.14)', SHEETLINE='rgba(0,0,0,.08)', DOCKTOP='rgba(250,248,244,.0)'),
}

def sub(s, d):
    for k, v in d.items():
        s = s.replace('@' + k + '@', v)
    return s

# ---------------------------------------------------------------- pieces
def cover(v, size, radius, key='shapes', big=False):
    s = ('<div class="cov" style="position:relative;width:@S@px;height:@S@px;border-radius:@R@px;overflow:hidden;background:{{ @V@.bg }};flex-shrink:0">'
         '<sc-for list="{{ @V@.@K@ }}" as="sh" hint-placeholder-count="3"><div style="position:absolute;{{ sh.s }}"></div></sc-for>')
    if big:
        s += ('<span aria-hidden="true" style="position:absolute;left:6cqw;top:6cqw;font:700 4.2cqw/1 @FONT@;letter-spacing:.16em;color:{{ @V@.ink }}">GNON</span>'
              '<span aria-hidden="true" style="position:absolute;left:6cqw;right:6cqw;bottom:6cqw;font:800 10.5cqw/.94 @FONT@;letter-spacing:-.035em;color:{{ @V@.ink }}">{{ @V@.t }}</span>')
    s += '</div>'
    return s.replace('@S@', str(size)).replace('@R@', str(radius)).replace('@V@', v).replace('@K@', key)

ICON = {
 'play': '<path d="M8 5.2v13.6a.6.6 0 0 0 .9.5l11-6.8a.6.6 0 0 0 0-1L8.9 4.7a.6.6 0 0 0-.9.5Z"/>',
 'pause': '<rect x="6.5" y="5" width="4" height="14" rx="1.2"/><rect x="13.5" y="5" width="4" height="14" rx="1.2"/>',
 'prev': '<path d="M17.6 5.6v12.8L8.4 12z"/><rect x="5" y="5.6" width="2.4" height="12.8" rx="1"/>',
 'next': '<path d="M6.4 5.6v12.8L15.6 12z"/><rect x="16.6" y="5.6" width="2.4" height="12.8" rx="1"/>',
 'shuffle': '<path d="M3 7h3.5c5 0 5 10 10 10H21m0 0-3-3m3 3-3 3M3 17h3.5c1.6 0 2.7-.9 3.6-2.1M14 8.2C14.8 7.5 15.7 7 17 7h4m0 0-3-3m3 3-3 3"/>',
 'repeat': '<path d="M17 3l3 3-3 3M4 11V9a3 3 0 0 1 3-3h13M7 21l-3-3 3-3M20 13v2a3 3 0 0 1-3 3H4"/>',
 'down': '<path d="m6 9 6 6 6-6"/>',
 'heart': '<path d="M12 20.2s-7.5-4.6-7.5-10.1A4.3 4.3 0 0 1 12 7.4a4.3 4.3 0 0 1 7.5 2.7c0 5.5-7.5 10.1-7.5 10.1Z"/>',
 'users': '<circle cx="9" cy="8.4" r="3.4"/><path d="M2.8 19.6a6.2 6.2 0 0 1 12.4 0"/><circle cx="17.2" cy="9.2" r="2.7"/><path d="M17.4 14.2a5.2 5.2 0 0 1 4.2 5.4"/>',
 'mic': '<rect x="9" y="3" width="6" height="11" rx="3"/><path d="M5.5 11.5a6.5 6.5 0 0 0 13 0M12 18v3"/>',
}
def svg_line(name, size, sw='1.8', extra=''):
    return f'<svg aria-hidden="true" viewBox="0 0 24 24" width="{size}" height="{size}" fill="none" stroke="currentColor" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"{extra}>{ICON[name]}</svg>'
def svg_fill(name, size, extra=''):
    return f'<svg aria-hidden="true" viewBox="0 0 24 24" width="{size}" height="{size}" fill="currentColor"{extra}>{ICON[name]}</svg>'

def swap_pair(a_inner, b_inner, size, a_var, b_var, abs_pos=True):
    """two stacked svgs that cross-fade with scale + blur (emil: icon swap)."""
    pos = 'position:absolute;top:0;left:0;'
    return (f'<svg aria-hidden="true" viewBox="0 0 24 24" width="{size}" height="{size}" style="{pos}{{{{ {a_var} }}}}">{a_inner}</svg>'
            f'<svg aria-hidden="true" viewBox="0 0 24 24" width="{size}" height="{size}" style="{pos}{{{{ {b_var} }}}}">{b_inner}</svg>')

OUTL = 'fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"'
TABS = [
 ('home', 'Início',
  f'<g {OUTL}><path d="M4 10.4 12 4l8 6.4V19a1 1 0 0 1-1 1h-4.5v-5.5h-5V20H5a1 1 0 0 1-1-1z"/></g>',
  '<g fill="currentColor"><path d="M4 10.4 12 4l8 6.4V19a1 1 0 0 1-1 1h-4.5v-5.5h-5V20H5a1 1 0 0 1-1-1z"/></g>'),
 ('mic', 'Estúdio',
  f'<g {OUTL}><rect x="9" y="3" width="6" height="11" rx="3"/><path d="M5.5 11.5a6.5 6.5 0 0 0 13 0M12 18v3"/></g>',
  f'<g fill="currentColor"><rect x="9" y="3" width="6" height="11" rx="3"/></g><g {OUTL}><path d="M5.5 11.5a6.5 6.5 0 0 0 13 0M12 18v3"/></g>'),
 ('disc', 'Biblioteca',
  f'<g {OUTL}><circle cx="12" cy="12" r="8.5"/><circle cx="12" cy="12" r="2.4"/></g>',
  '<g fill="currentColor"><path fill-rule="evenodd" d="M12 3.5a8.5 8.5 0 1 0 0 17 8.5 8.5 0 0 0 0-17Zm0 6.1a2.4 2.4 0 1 1 0 4.8 2.4 2.4 0 0 1 0-4.8Z"/></g>'),
 ('user', 'Perfil',
  f'<g {OUTL}><circle cx="12" cy="8.2" r="3.8"/><path d="M4.5 20a7.5 7.5 0 0 1 15 0"/></g>',
  '<g fill="currentColor"><circle cx="12" cy="8.2" r="3.8"/><path d="M4.5 20.5a7.5 7.5 0 0 1 15 0Z"/></g>'),
]

def tab_button(tid, label, outl, fill):
    return (f'<button type="button" class="press" onClick="{{{{ {tid}Pick }}}}" aria-label="{label}" aria-current="{{{{ {tid}Cur }}}}" '
            f'style="position:relative;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:4px;height:100%;min-height:44px;color:{{{{ {tid}C }}}};transition:color 200ms var(--ease-out),transform 120ms var(--ease-out),opacity 120ms var(--ease-out)">'
            f'<span aria-hidden="true" style="position:relative;width:24px;height:24px;display:block">'
            + swap_pair(outl, fill, 24, f'{tid}Out', f'{tid}Fil') +
            f'</span><span style="font:600 10.5px/1 @FONT@;letter-spacing:.01em">{label}</span></button>')

def tabbar(mode):
    inner = ''.join(tab_button(*t) for t in TABS)
    if mode == 'A':
        return ('<nav class="dock glass" aria-label="Navegação principal" style="position:absolute;left:0;right:0;bottom:0;height:84px;background:@TABBG@;'
                '-webkit-backdrop-filter:blur(22px) saturate(1.5);backdrop-filter:blur(22px) saturate(1.5);box-shadow:0 -1px 0 @HAIR@;'
                'display:grid;grid-template-columns:repeat(4,minmax(0,1fr));padding:0 4px 28px;z-index:5">' + inner + '</nav>')
    return ('<nav class="dock glass" aria-label="Navegação principal" style="position:absolute;left:16px;right:16px;bottom:24px;height:64px;border-radius:32px;background:@TABBG@;'
            '-webkit-backdrop-filter:blur(26px) saturate(1.7);backdrop-filter:blur(26px) saturate(1.7);box-shadow:0 0 0 1px @HAIR@,0 12px 32px @SHADOW@;'
            'display:grid;grid-template-columns:repeat(4,minmax(0,1fr));padding:0 6px;z-index:5">' + inner + '</nav>')

def miniplayer(mode):
    if mode == 'A':
        box = ('position:absolute;left:8px;right:8px;bottom:92px;height:56px;border-radius:8px;background:{{ miniBg }};'
               'transition:background-color 500ms var(--ease-out);box-shadow:0 6px 18px @SHADOW@;')
        cls = 'dock'
    else:
        box = ('position:absolute;left:16px;right:16px;bottom:98px;height:60px;border-radius:18px;background:@GLASS@;'
               '-webkit-backdrop-filter:blur(26px) saturate(1.7);backdrop-filter:blur(26px) saturate(1.7);box-shadow:0 0 0 1px @HAIR@,0 10px 28px @SHADOW@;')
        cls = 'dock glass'
    csz, crad = (40, 5) if mode == 'A' else (44, 9)
    return (f'<div class="{cls}" style="{box}z-index:4;display:flex;align-items:center;overflow:hidden;padding:0 4px 0 8px;gap:2px">'
            '<button type="button" class="press" onClick="{{ openSheet }}" aria-label="Abrir Tocando agora" style="display:flex;align-items:center;gap:10px;flex:1;min-width:0;height:100%;text-align:left">'
            + cover('cur', csz, crad, 'shapes') +
            '<span style="display:flex;flex-direction:column;gap:2px;min-width:0;flex:1">'
            '<span class="ell" style="font:700 14px/1.15 @FONT@">{{ cur.t }}</span>'
            '<span class="ell" style="font:500 12px/1.15 @FONT@;color:@MUTED@">{{ cur.a }}</span></span></button>'
            '<button type="button" class="press" onClick="{{ toggleLike }}" aria-label="{{ likeLabel }}" style="position:relative;width:44px;height:44px;flex-shrink:0;color:{{ likeColor }}">'
            '<span aria-hidden="true" style="position:absolute;top:10px;left:10px;width:24px;height:24px;display:block">'
            + swap_pair(svg_line('heart', 24).split('>', 1)[1].rsplit('</svg>', 1)[0].join(['<g ' + OUTL + '>', '</g>']),
                        '<g fill="currentColor">' + ICON['heart'] + '</g>', 24, 'likeOut', 'likeFil') +
            '</span></button>'
            '<button type="button" class="press" onClick="{{ toggle }}" aria-label="{{ playLabel }}" style="position:relative;width:44px;height:44px;flex-shrink:0">'
            '<span aria-hidden="true" style="position:absolute;top:10px;left:10px;width:24px;height:24px;display:block">'
            + swap_pair('<g fill="currentColor">' + ICON['play'] + '</g>', '<g fill="currentColor">' + ICON['pause'] + '</g>', 24, 'playSt', 'pauseSt') +
            '</span></button>'
            '<div aria-hidden="true" style="position:absolute;left:8px;right:8px;bottom:0;height:2px;border-radius:1px;background:@TRACK@;overflow:hidden">'
            '<div style="height:100%;background:@FG@;transform:scaleX({{ prog }});transform-origin:0 50%;transition:transform 260ms linear"></div></div>'
            '</div>')

def sheet(mode):
    sbg = '{{ sheetBg }}' if mode == 'A' else '@BG@'
    artr = 8 if mode == 'A' else 14
    wt = 800 if mode == 'A' else 700
    return (
     f'<div data-sheet role="dialog" aria-label="Tocando agora" aria-hidden="{{{{ sheetHidden }}}}" style="position:absolute;left:0;right:0;bottom:0;top:44px;border-radius:22px 22px 0 0;background:{sbg};'
     'transform:{{ sheetT }};transition:transform 460ms cubic-bezier(.32,.72,0,1);will-change:transform;overflow:hidden;display:flex;flex-direction:column;box-shadow:0 -1px 0 @SHEETLINE@;z-index:20">'
     # grab zone
     '<div onPointerDown="{{ gDown }}" onPointerMove="{{ gMove }}" onPointerUp="{{ gUp }}" onPointerCancel="{{ gUp }}" style="position:relative;flex-shrink:0;height:68px;display:flex;align-items:center;justify-content:space-between;padding:8px 8px 0;touch-action:none;cursor:grab">'
     '<span aria-hidden="true" style="position:absolute;top:8px;left:50%;margin-left:-18px;width:36px;height:5px;border-radius:3px;background:@TRACK@"></span>'
     '<button type="button" class="press" onClick="{{ closeSheet }}" aria-label="Fechar Tocando agora" style="width:44px;height:44px;display:flex;align-items:center;justify-content:center">'
     + svg_line('down', 24, '2') +
     '</button><span style="font:700 11px/1 @FONT@;letter-spacing:.12em;color:@MUTED@">TOCANDO AGORA</span><span aria-hidden="true" style="width:44px"></span></div>'
     # art
     '<div style="padding:4px 24px 0;display:flex;justify-content:center"><div style="transform:{{ artT }};transition:transform 420ms cubic-bezier(.23,1,.32,1);transform-origin:50% 60%;box-shadow:0 18px 40px @SHADOW@;border-radius:' + str(artr) + 'px">'
     + cover('cur', 342, artr, 'shapesP', True) +
     '</div></div>'
     # info
     '<div style="display:flex;align-items:center;gap:12px;padding:24px 24px 0">'
     '<div style="display:flex;flex-direction:column;gap:4px;min-width:0;flex:1">'
     f'<span class="ell" style="font:{wt} 24px/1.1 @FONT@;letter-spacing:-.02em">{{{{ cur.t }}}}</span>'
     '<span class="ell" style="font:500 17px/1.2 @FONT@;color:@MUTED@">{{ cur.a }}</span></div>'
     '<button type="button" class="press" onClick="{{ toggleLike }}" aria-label="{{ likeLabel }}" style="position:relative;width:44px;height:44px;flex-shrink:0;color:{{ likeColor }}">'
     '<span aria-hidden="true" style="position:absolute;top:8px;left:8px;width:28px;height:28px;display:block">'
     + swap_pair('<g ' + OUTL + '>' + ICON['heart'] + '</g>', '<g fill="currentColor">' + ICON['heart'] + '</g>', 28, 'likeOut', 'likeFil') +
     '</span></button></div>'
     # scrubber
     '<div style="padding:12px 24px 0"><div style="height:4px;border-radius:2px;background:@TRACK@;overflow:hidden">'
     '<div style="height:100%;background:@FG@;transform:scaleX({{ prog }});transform-origin:0 50%;transition:transform 260ms linear"></div></div>'
     '<div class="mono" style="display:flex;justify-content:space-between;margin-top:8px;font:500 12px/1 @FONT@;color:@MUTED@"><span>{{ elapsed }}</span><span>{{ remain }}</span></div></div>'
     # controls
     '<div style="display:flex;align-items:center;justify-content:space-between;padding:10px 24px 0">'
     '<button type="button" class="press" aria-label="Aleatório" style="width:44px;height:44px;display:flex;align-items:center;justify-content:center;color:@MUTED@">' + svg_line('shuffle', 22) + '</button>'
     '<button type="button" class="press" onClick="{{ prevTrack }}" aria-label="Faixa anterior" style="width:56px;height:56px;display:flex;align-items:center;justify-content:center">' + svg_fill('prev', 30) + '</button>'
     '<button type="button" class="press" onClick="{{ toggle }}" aria-label="{{ playLabel }}" style="position:relative;width:72px;height:72px;border-radius:50%;background:@FG@;color:@BG@">'
     '<span aria-hidden="true" style="position:absolute;top:20px;left:20px;width:32px;height:32px;display:block">'
     + swap_pair('<g fill="currentColor">' + ICON['play'] + '</g>', '<g fill="currentColor">' + ICON['pause'] + '</g>', 32, 'playSt', 'pauseSt') +
     '</span></button>'
     '<button type="button" class="press" onClick="{{ nextTrack }}" aria-label="Próxima faixa" style="width:56px;height:56px;display:flex;align-items:center;justify-content:center">' + svg_fill('next', 30) + '</button>'
     '<button type="button" class="press" aria-label="Repetir" style="width:44px;height:44px;display:flex;align-items:center;justify-content:center;color:@MUTED@">' + svg_line('repeat', 22) + '</button>'
     '</div>'
     # actions
     '<div style="display:flex;gap:10px;padding:18px 24px 0">'
     '<button type="button" class="press" onClick="{{ toggleSing }}" aria-pressed="{{ singPressed }}" style="flex:1;height:48px;border-radius:24px;display:flex;align-items:center;justify-content:center;gap:8px;background:{{ singBg }};color:{{ singFg }};font:600 14px/1 @FONT@;transition:background-color 200ms var(--ease-out),color 200ms var(--ease-out),transform 120ms var(--ease-out)">'
     + svg_line('mic', 18) + '{{ singLabel }}</button>'
     '<button type="button" class="press" aria-label="Enviar em Feat" style="flex:1;height:48px;border-radius:24px;display:flex;align-items:center;justify-content:center;gap:8px;background:@SURF@;color:@FG@;font:600 14px/1 @FONT@">'
     + svg_line('users', 18) + 'Enviar em Feat</button></div>'
     '</div>')

# ---------------------------------------------------------------- screens
def screen_A():
    tile = ('<button type="button" class="press rise" onClick="{{ t.play }}" style="--d:{{ t.d }}ms;display:flex;align-items:center;gap:10px;height:56px;border-radius:6px;background:@SURF@;overflow:hidden;text-align:left;padding:0;min-width:0">'
            + cover('t', 56, 0, 'shapes') +
            '<span class="clamp2" style="flex:1;min-width:0;font:700 13px/1.2 @FONT@;color:{{ t.titleC }}">{{ t.t }}</span>'
            '<sc-if value="{{ t.eq }}" hint-placeholder-val="{{ false }}"><span aria-hidden="true" style="display:flex;align-items:flex-end;gap:2px;height:14px;margin-right:12px;flex-shrink:0">'
            '<i class="eqb" style="animation-delay:0ms"></i><i class="eqb" style="animation-delay:180ms"></i><i class="eqb" style="animation-delay:90ms"></i></span></sc-if>'
            '</button>')
    def shelf(title, lst, d, hid):
        return ('<section class="rise" aria-labelledby="@HID@" style="--d:@D@ms;display:flex;flex-direction:column;gap:12px">'
                '<h2 id="@HID@" style="margin:0;padding:0 16px;font:800 22px/1.1 @FONT@;letter-spacing:-.02em">@T@</h2>'
                '<div class="nosb" style="display:flex;gap:14px;overflow-x:auto;scroll-snap-type:x mandatory;scroll-padding-left:16px;padding:0 16px">'
                '<sc-for list="{{ @L@ }}" as="c" hint-placeholder-count="4">'
                '<button type="button" class="press" onClick="{{ c.play }}" style="flex:0 0 148px;scroll-snap-align:start;display:flex;flex-direction:column;gap:8px;text-align:left;min-width:0">'
                + cover('c', 148, 8, 'shapes') +
                '<span style="display:flex;flex-direction:column;gap:2px;min-width:0"><span class="ell" style="font:700 14px/1.2 @FONT@;color:{{ c.titleC }}">{{ c.t }}</span>'
                '<span class="clamp2" style="font:500 13px/1.25 @FONT@;color:@MUTED@">{{ c.a }}</span></span></button></sc-for></div></section>'
                ).replace('@HID@', hid).replace('@D@', str(d)).replace('@T@', title).replace('@L@', lst)
    return (
     '<div class="nosb" onScroll="{{ onScroll }}" style="position:absolute;top:0;left:0;width:390px;height:844px;overflow-y:auto;overflow-x:hidden">'
     '<div style="position:relative;width:390px;padding:56px 0 220px;display:flex;flex-direction:column;gap:28px">'
     '<div aria-hidden="true" style="position:absolute;top:0;left:0;right:0;height:380px;background:{{ tintBg }};opacity:{{ tintO }};transition:background-color 500ms var(--ease-out);-webkit-mask-image:linear-gradient(180deg,#000 0%,transparent 100%);mask-image:linear-gradient(180deg,#000 0%,transparent 100%)"></div>'
     # header
     '<header class="rise" style="--d:0ms;position:relative;display:flex;align-items:center;gap:10px;padding:0 16px">'
     '<button type="button" class="press" aria-label="Seu perfil" style="width:44px;height:44px;border-radius:50%;background:@ACC@;color:@ACCINK@;font:800 18px/1 @FONT@;display:flex;align-items:center;justify-content:center;flex-shrink:0">G</button>'
     '<div class="nosb" style="display:flex;gap:2px;overflow-x:auto;flex:1;min-width:0">'
     '<sc-for list="{{ chips }}" as="ch" hint-placeholder-count="4"><button type="button" class="press" onClick="{{ ch.pick }}" aria-pressed="{{ ch.on }}" style="flex-shrink:0;height:44px;display:flex;align-items:center">'
     '<span style="height:34px;padding:0 14px;border-radius:17px;display:flex;align-items:center;font:600 13px/1 @FONT@;background:{{ ch.bg }};color:{{ ch.fg }};transition:background-color 200ms var(--ease-out),color 200ms var(--ease-out)">{{ ch.label }}</span></button></sc-for>'
     '</div></header>'
     # tiles
     '<section aria-label="Tocadas recentemente" style="position:relative;display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px;padding:0 16px">'
     '<sc-for list="{{ tiles }}" as="t" hint-placeholder-count="6">' + tile + '</sc-for></section>'
     # voice card
     '<section class="rise" aria-label="Sua voz" style="--d:170ms;padding:0 16px"><div style="display:flex;align-items:center;gap:12px;padding:14px;border-radius:12px;background:@SURF@">'
     '<span aria-hidden="true" style="width:44px;height:44px;border-radius:50%;background:@SURF2@;display:flex;align-items:center;justify-content:center;flex-shrink:0;color:@FG@">' + svg_line('mic', 22) + '</span>'
     '<span style="display:flex;flex-direction:column;gap:2px;min-width:0;flex:1"><span style="font:700 15px/1.2 @FONT@">Sua voz está pronta</span>'
     '<span style="font:500 13px/1.3 @FONT@;color:@MUTED@">A IA canta com você.</span></span>'
     '<button type="button" class="press" style="height:44px;padding:0 16px;border-radius:22px;background:@ACC@;color:@ACCINK@;font:700 14px/1 @FONT@;flex-shrink:0">Criar faixa</button></div></section>'
     + shelf('Feats para você', 'feats', 210, 'feats-a') + shelf('Em alta na comunidade', 'hot', 250, 'hot-a') +
     # official
     '<section class="rise" aria-labelledby="of-a" style="--d:290ms;display:flex;flex-direction:column;gap:12px;padding:0 16px">'
     '<h2 id="of-a" style="margin:0;font:800 22px/1.1 @FONT@;letter-spacing:-.02em">Do perfil oficial</h2>'
     '<article style="display:flex;flex-direction:column;gap:14px;padding:16px;border-radius:12px;background:@SURF@">'
     '<div style="display:flex;align-items:center;gap:12px"><span aria-hidden="true" style="width:40px;height:40px;border-radius:50%;background:@ACC@;color:@ACCINK@;display:flex;align-items:center;justify-content:center;font:800 18px/1 @FONT@;flex-shrink:0">G</span>'
     '<span style="display:flex;flex-direction:column;gap:1px;min-width:0;flex:1"><span style="display:flex;align-items:center;gap:6px;font:700 15px/1.2 @FONT@">GNON PRO MUSIC '
     '<svg role="img" aria-label="Perfil verificado" width="15" height="15" viewBox="0 0 24 24"><circle cx="12" cy="12" r="10" fill="@ACC@"/><path d="m7.5 12.5 3 3 6-6.5" fill="none" stroke="@ACCINK@" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg></span>'
     '<span style="font:500 13px/1.2 @FONT@;color:@MUTED@">@gnonpromusic · Fixado</span></span></div>'
     '<p style="margin:0;font:400 15px/1.45 @FONT@;text-wrap:pretty">Bem-vindo! Grave sua voz no Estúdio e crie sua primeira faixa hoje.</p>'
     '<button type="button" class="press" onClick="{{ official.play }}" style="display:flex;align-items:center;gap:12px;padding-top:14px;border-top:1px solid @HAIR@;text-align:left;min-width:0">'
     + cover('official', 52, 6, 'shapes') +
     '<span style="display:flex;flex-direction:column;gap:2px;min-width:0;flex:1"><span class="ell" style="font:700 15px/1.2 @FONT@;color:{{ official.titleC }}">{{ official.t }}</span>'
     '<span style="font:500 13px/1.2 @FONT@;color:@MUTED@">Pop · 2:48</span></span>'
     '<span aria-hidden="true" style="width:44px;height:44px;border-radius:50%;background:@FG@;color:@BG@;display:flex;align-items:center;justify-content:center;flex-shrink:0">' + svg_fill('play', 18) + '</span></button>'
     '</article></section>'
     '</div></div>')

def screen_BC():
    def shelf():
        return ('<section class="rise" aria-labelledby="new-b" style="--d:150ms;display:flex;flex-direction:column;gap:12px">'
                '<div style="display:flex;align-items:baseline;justify-content:space-between;padding:0 8px 0 20px"><h2 id="new-b" style="margin:0;font:700 22px/1.1 @FONT@;letter-spacing:-.018em">Para você</h2>'
                '<button type="button" class="press" style="height:44px;padding:0 12px;font:600 15px/1 @FONT@;color:@ACC@">Ver tudo</button></div>'
                '<div class="nosb" style="display:flex;gap:14px;overflow-x:auto;scroll-snap-type:x mandatory;scroll-padding-left:20px;padding:0 20px">'
                '<sc-for list="{{ shelf }}" as="c" hint-placeholder-count="4">'
                '<button type="button" class="press" onClick="{{ c.play }}" style="flex:0 0 156px;scroll-snap-align:start;display:flex;flex-direction:column;gap:9px;text-align:left;min-width:0">'
                + cover('c', 156, 12, 'shapes') +
                '<span style="display:flex;flex-direction:column;gap:2px;min-width:0"><span class="ell" style="font:600 15px/1.2 @FONT@;color:{{ c.titleC }}">{{ c.t }}</span>'
                '<span class="clamp2" style="font:400 13px/1.25 @FONT@;color:@MUTED@">{{ c.a }}</span></span></button></sc-for></div></section>')
    row = ('<button type="button" class="press" onClick="{{ r.play }}" style="display:flex;align-items:center;gap:12px;width:100%;padding:10px 0;text-align:left;min-width:0">'
           + cover('r', 56, 9, 'shapes') +
           '<span style="display:flex;flex-direction:column;gap:2px;min-width:0;flex:1"><span class="ell" style="font:600 16px/1.2 @FONT@;color:{{ r.titleC }}">{{ r.t }}</span>'
           '<span class="ell" style="font:400 14px/1.2 @FONT@;color:@MUTED@">{{ r.a }} · {{ r.g }}</span></span>'
           '<span aria-hidden="true" style="width:44px;height:44px;display:flex;align-items:center;justify-content:center;flex-shrink:0;color:@ACC@">' + svg_fill('play', 20) + '</span></button>')
    return (
     # collapsed top bar
     '<div aria-hidden="true" style="position:absolute;top:0;left:0;right:0;height:96px;z-index:3;pointer-events:none;opacity:{{ barO }};background:@TABBG@;-webkit-backdrop-filter:blur(24px) saturate(1.6);backdrop-filter:blur(24px) saturate(1.6);box-shadow:0 1px 0 @HAIR@">'
     '<span style="position:absolute;left:0;right:0;bottom:12px;text-align:center;font:600 17px/1 @FONT@">Início</span></div>'
     '<div class="nosb" onScroll="{{ onScroll }}" style="position:absolute;top:0;left:0;width:390px;height:844px;overflow-y:auto;overflow-x:hidden">'
     '<div style="position:relative;width:390px;padding:56px 0 230px;display:flex;flex-direction:column;gap:28px">'
     '<header class="rise" style="--d:0ms;display:flex;align-items:center;justify-content:space-between;padding:0 20px 0 20px;height:48px">'
     '<h1 style="margin:0;font:700 34px/1.05 @FONT@;letter-spacing:-.024em">Início</h1>'
     '<button type="button" class="press" aria-label="Seu perfil" style="width:44px;height:44px;border-radius:50%;background:@ACC@;color:@ACCINK@;font:700 17px/1 @FONT@;display:flex;align-items:center;justify-content:center">G</button></header>'
     # feature
     '<section class="rise" aria-labelledby="feat-b" style="--d:50ms;display:flex;flex-direction:column;gap:12px;padding:0 20px">'
     '<div style="display:flex;flex-direction:column;gap:4px"><span style="font:700 11px/1 @FONT@;letter-spacing:.08em;color:@ACC@">NOVO NA COMUNIDADE</span>'
     '<h2 id="feat-b" style="margin:2px 0 0;font:700 22px/1.15 @FONT@;letter-spacing:-.018em">{{ feat.t }}</h2>'
     '<span style="font:400 15px/1.3 @FONT@;color:@MUTED@">{{ feat.a }}</span></div>'
     '<div style="position:relative;border-radius:16px;overflow:hidden;box-shadow:0 14px 34px @SHADOW@">'
     + cover('feat', 350, 16, 'shapesP', True) +
     '<button type="button" class="press" onClick="{{ feat.play }}" aria-label="{{ feat.playLabel }}" style="position:absolute;right:14px;bottom:14px;width:48px;height:48px;border-radius:50%;background:rgba(0,0,0,.42);-webkit-backdrop-filter:blur(14px);backdrop-filter:blur(14px);color:#fff;display:flex;align-items:center;justify-content:center">'
     + svg_fill('play', 20) + '</button></div></section>'
     # voice
     '<section class="rise" aria-label="Sua voz" style="--d:110ms;padding:0 20px"><div style="display:flex;align-items:center;gap:12px;padding:14px;border-radius:16px;background:@SURF@">'
     '<span aria-hidden="true" style="width:44px;height:44px;border-radius:50%;background:@ACC@;color:@ACCINK@;display:flex;align-items:center;justify-content:center;flex-shrink:0">' + svg_line('mic', 22) + '</span>'
     '<span style="display:flex;flex-direction:column;gap:2px;min-width:0;flex:1"><span style="font:600 16px/1.2 @FONT@">Sua voz está pronta</span>'
     '<span style="font:400 14px/1.3 @FONT@;color:@MUTED@">A IA canta com você.</span></span>'
     '<button type="button" class="press" style="height:44px;padding:0 18px;border-radius:22px;background:@FG@;color:@BG@;font:600 15px/1 @FONT@;flex-shrink:0">Criar faixa</button></div></section>'
     + shelf() +
     # list
     '<section class="rise" aria-labelledby="of-b" style="--d:190ms;display:flex;flex-direction:column;gap:6px;padding:0 20px">'
     '<h2 id="of-b" style="margin:0;font:700 22px/1.1 @FONT@;letter-spacing:-.018em">Do perfil oficial</h2>'
     '<div style="display:flex;flex-direction:column;padding-top:4px"><sc-for list="{{ rows }}" as="r" hint-placeholder-count="3">'
     '<div style="border-top:1px solid @HAIR@">' + row + '</div></sc-for></div></section>'
     '</div></div>')

# ---------------------------------------------------------------- script
JS = r'''
class Component extends DCLogic {
  componentDidMount() {
    this._rm = !!(window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches);
    this._x = 0; this._v = 0; this._goal = 0; this._last = 0; this._raf = 0; this._g = null;
    this._timer = setInterval(() => {
      const S = this.state || {};
      if (!S.playing) return;
      const ms = (S.ms === undefined ? 64000 : S.ms) + 250;
      if (ms >= (this._dur || 168) * 1000) { this.setState({ cur: ((S.cur || 0) + 1) % 12, ms: 0 }); return; }
      this.setState({ ms: ms });
    }, 250);
    this._key = (e) => { if (e.key === 'Escape' && (this.state || {}).sheet) this.setState({ sheet: false }); };
    window.addEventListener('keydown', this._key);
  }
  componentWillUnmount() {
    if (this._raf) cancelAnimationFrame(this._raf);
    if (this._timer) clearInterval(this._timer);
    if (this._key) window.removeEventListener('keydown', this._key);
  }
  _start() {
    if (this._raf || this._rm) return;
    this._last = 0;
    const loop = (now) => {
      if (!this._last) this._last = now;
      const dt = Math.min(0.032, (now - this._last) / 1000);
      this._last = now;
      const a = 170 * (this._goal - this._x) - 26 * this._v;
      this._v += a * dt;
      this._x += this._v * dt;
      if (Math.abs(this._v) < 0.0008 && Math.abs(this._goal - this._x) < 0.0008) {
        this._x = this._goal; this._v = 0; this._raf = 0;
        this.setState({ tx: this._x });
        return;
      }
      this.setState({ tx: this._x });
      this._raf = requestAnimationFrame(loop);
    };
    this._raf = requestAnimationFrame(loop);
  }
  renderVals() {
    const S = this.state || {};
    const MODE = '@MODE@';
    const BG = '@BG@';
    const tx = S.tx || 0;
    const sy = S.sy || 0;
    const cur = S.cur === undefined ? 0 : S.cur;
    const playing = !!S.playing;
    const sheet = !!S.sheet;
    const tab = S.tab || 'home';
    const chip = S.chip || 0;
    const sing = !!S.sing;
    const likes = S.likes || { 0: true };
    const ms = S.ms === undefined ? 64000 : S.ms;
    const fx = (v) => v.toFixed(2);
    const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
    const hx = (h) => [parseInt(h.slice(1, 3), 16), parseInt(h.slice(3, 5), 16), parseInt(h.slice(5, 7), 16)];
    const mix = (a, b, t) => { const A = hx(a), B = hx(b); return 'rgb(' + A.map((v, i) => Math.round(v + (B[i] - v) * t)).join(',') + ')'; };

    const TR = [
      { t: 'Primeiro Verso', a: 'GNON PRO MUSIC', g: 'Pop', d: 168, ty: 'sun', bg: '#E9C46A', fg: '#1B1205' },
      { t: 'Ouro Líquido', a: 'Nina Alves', g: 'Pop', d: 192, ty: 'ring', bg: '#161310', fg: '#E9C46A' },
      { t: 'Frequência', a: 'Theo Prado', g: 'Eletrônica', d: 176, ty: 'bars', bg: '#2F43E5', fg: '#F4F1EA' },
      { t: 'Órbita', a: 'Duda Rocha feat. MC Tavin', g: 'Trap', d: 151, ty: 'moon', bg: '#F0663A', fg: '#0F2F30' },
      { t: 'Noite Aberta', a: 'Lia Sampaio', g: 'R&B', d: 220, ty: 'arch', bg: '#15172B', fg: '#F2B8C6' },
      { t: 'Eco', a: 'Caio Menezes', g: 'Indie', d: 185, ty: 'ring', bg: '#DCD8CC', fg: '#1D1D1B' },
      { t: 'Maré', a: 'Bia Nogueira feat. Rafa Lins', g: 'Pop', d: 174, ty: 'stripes', bg: '#0F5C4D', fg: '#CFEA7A' },
      { t: 'Duo', a: 'Nina Alves feat. Theo Prado', g: 'Dance', d: 203, ty: 'twin', bg: '#EFE7DA', fg: '#D9482B', fg2: '#1D1D1B' },
      { t: 'Pulso', a: 'Theo Prado', g: 'Eletrônica', d: 188, ty: 'dots', bg: '#1B1B1F', fg: '#F4F1EA' },
      { t: 'Areia', a: 'Caio Menezes', g: 'Folk', d: 211, ty: 'sun', bg: '#C9B28A', fg: '#3B2A1E' },
      { t: 'Compasso', a: 'Lia Sampaio', g: 'Jazz', d: 197, ty: 'bars', bg: '#F4F1EA', fg: '#161310' },
      { t: 'Brasa', a: 'Duda Rocha', g: 'Funk', d: 162, ty: 'arch', bg: '#B3321F', fg: '#F4F1EA' }
    ];
    const P = (l, t, w, h, col, r, dx) => ({ s: 'left:' + l + '%;top:' + t + '%;width:' + w + '%;height:' + h + '%;background:' + col + ';border-radius:' + r + ';transform:translate3d(' + fx(dx) + 'px,0,0)' });
    const SH = {
      sun: (c, x) => [P(20, 10, 60, 60, c.fg, '50%', x)],
      ring: (c, x) => [P(16, 8, 64, 64, c.fg, '50%', x * 0.6), P(32, 24, 32, 32, c.bg, '50%', x)],
      bars: (c, x) => [26, 46, 34, 58, 30].map((h, i) => P(15 + i * 14.5, 72 - h, 9, h, c.fg, '999px 999px 0 0', x * (0.5 + i * 0.15))),
      moon: (c, x) => [P(38, -14, 70, 70, c.fg, '50%', x), P(12, 52, 12, 12, c.fg, '50%', x * 0.5)],
      arch: (c, x) => [P(20, 30, 60, 42, c.fg, '999px 999px 0 0', x * 0.8), P(41, 10, 18, 18, c.fg, '50%', x * 1.2)],
      stripes: (c, x) => [0, 1, 2, 3].map((i) => P(10, 12 + i * 15, 80, 9, c.fg, '999px', x * (0.4 + i * 0.3))),
      twin: (c, x) => [P(10, 12, 54, 54, c.fg, '50%', x * 0.6), P(36, 12, 54, 54, c.fg2 || c.fg, '50%', x)],
      dots: (c, x) => [0, 1, 2, 3, 4, 5, 6, 7, 8].map((i) => P(18 + (i % 3) * 24, 10 + Math.floor(i / 3) * 20, 14, 14, c.fg, '50%', x * (0.4 + (i % 3) * 0.25)))
    };
    const play = (i) => () => {
      if (i === cur) this.setState({ playing: !playing });
      else this.setState({ cur: i, playing: true, ms: 0 });
    };
    const view = (i) => {
      const c = TR[i];
      const isCur = i === cur;
      return {
        id: i, t: c.t, a: c.a, g: c.g, bg: c.bg, ink: c.fg,
        shapes: SH[c.ty](c, 0), shapesP: SH[c.ty](c, tx * 10),
        titleC: isCur ? '@ACC@' : '@FG@', eq: isCur && playing,
        playLabel: (isCur && playing ? 'Pausar ' : 'Tocar ') + c.t, play: play(i)
      };
    };
    const list = (ids) => ids.map(view);
    this._dur = TR[cur].d;

    const swap = (on) => (on
      ? 'opacity:1;transform:scale(1);filter:blur(0px);transition:opacity 180ms cubic-bezier(.23,1,.32,1),transform 180ms cubic-bezier(.23,1,.32,1),filter 180ms cubic-bezier(.23,1,.32,1)'
      : 'opacity:0;transform:scale(.6);filter:blur(2px);transition:opacity 180ms cubic-bezier(.23,1,.32,1),transform 180ms cubic-bezier(.23,1,.32,1),filter 180ms cubic-bezier(.23,1,.32,1)');
    const fmt = (s) => Math.floor(s / 60) + ':' + ('0' + Math.floor(s % 60)).slice(-2);
    const dur = TR[cur].d;
    const el = Math.min(dur, Math.floor(ms / 1000));
    const liked = !!likes[cur];

    const TABN = ['home', 'mic', 'disc', 'user'];
    const tabs = {};
    TABN.forEach((id) => {
      const on = tab === id;
      tabs[id + 'C'] = on ? '@TABON@' : '@MUTED@';
      tabs[id + 'Out'] = swap(!on);
      tabs[id + 'Fil'] = swap(on);
      tabs[id + 'Cur'] = on ? 'page' : 'false';
      tabs[id + 'Pick'] = () => this.setState({ tab: id });
    });

    const CH = ['Tudo', 'Minha voz', 'Feats', 'Seguindo'];
    const chips = CH.map((label, i) => ({
      label: label, on: chip === i ? 'true' : 'false',
      bg: chip === i ? '@ACC@' : '@SURF2@', fg: chip === i ? '@ACCINK@' : '@FG@',
      pick: () => this.setState({ chip: i })
    }));
    const tiles = [0, 1, 2, 3, 4, 5].map((i) => Object.assign(view(i), { d: 40 + i * 35 }));

    const move = (e) => {
      if (this._rm) return;
      const r = e.currentTarget.getBoundingClientRect();
      if (!r.width) return;
      this._goal = clamp(((e.clientX - r.left) / r.width) * 2 - 1, -1, 1);
      this._start();
    };
    const leave = () => { this._goal = 0; this._start(); };
    const scroll = (e) => {
      const y = Math.min(400, e.currentTarget.scrollTop);
      if (y !== (this.state || {}).sy) this.setState({ sy: y });
    };

    const T_SHEET = 'transform 460ms cubic-bezier(.32,.72,0,1)';
    const T_APP = 'transform 460ms cubic-bezier(.32,.72,0,1), border-radius 460ms cubic-bezier(.32,.72,0,1)';
    const APP_OPEN = 'scale(0.93) translateY(6px)';
    const APP_SHUT = 'scale(1) translateY(0px)';
    const gDown = (e) => {
      if (e.target && e.target.closest && e.target.closest('button')) return;
      const z = e.currentTarget;
      const sh = z.closest('[data-sheet]');
      if (!sh) return;
      const root = sh.parentElement;
      this._g = { id: e.pointerId, y0: e.clientY, y: e.clientY, t: e.timeStamp, vy: 0, d: 0, sh: sh, root: root, h: sh.getBoundingClientRect().height };
      try { z.setPointerCapture(e.pointerId); } catch (err) { /* ignore */ }
      sh.style.transition = 'none';
      const app = root.querySelector('[data-app]'); if (app) app.style.transition = 'none';
    };
    const gMove = (e) => {
      const g = this._g;
      if (!g || g.id !== e.pointerId) return;
      let d = e.clientY - g.y0;
      if (d < 0) d = -((-d * 120 * 0.55) / (120 + 0.55 * -d));
      const dt = Math.max(1, e.timeStamp - g.t);
      g.vy = 0.7 * g.vy + 0.3 * ((e.clientY - g.y) / dt);
      g.y = e.clientY; g.t = e.timeStamp; g.d = d;
      g.sh.style.transform = 'translate3d(0,' + d.toFixed(1) + 'px,0)';
      const p = clamp(d / g.h, 0, 1);
      const scrim = g.root.querySelector('[data-scrim]'); if (scrim) scrim.style.opacity = (0.55 * (1 - p)).toFixed(3);
      const app = g.root.querySelector('[data-app]'); if (app) app.style.transform = 'scale(' + (0.93 + 0.07 * p).toFixed(4) + ') translateY(' + (6 * (1 - p)).toFixed(2) + 'px)';
    };
    const gUp = (e) => {
      const g = this._g;
      if (!g || g.id !== e.pointerId) return;
      this._g = null;
      const close = g.d > g.h * 0.28 || g.vy > 0.6;
      g.sh.style.transition = T_SHEET;
      const app = g.root.querySelector('[data-app]'); if (app) app.style.transition = T_APP;
      const scrim = g.root.querySelector('[data-scrim]');
      if (close) {
        g.sh.style.transform = 'translate3d(0,100%,0)';
        if (scrim) scrim.style.opacity = '0';
        if (app) app.style.transform = APP_SHUT;
        this.setState({ sheet: false });
      } else {
        g.sh.style.transform = 'translate3d(0,0,0)';
        if (scrim) scrim.style.opacity = '0.55';
        if (app) app.style.transform = APP_OPEN;
      }
    };

    return Object.assign({
      cur: view(cur),
      feat: view(6),
      official: view(0),
      feats: list([3, 6, 7, 1, 4]),
      hot: list([2, 8, 5, 11, 9]),
      shelf: list([1, 3, 7, 4, 9]),
      rows: list([0, 10, 5]),
      tiles: tiles,
      chips: chips,
      appT: sheet ? APP_OPEN : APP_SHUT,
      appR: sheet ? '22px' : '0px',
      scrimO: sheet ? 0.55 : 0,
      scrimPE: sheet ? 'auto' : 'none',
      sheetT: sheet ? 'translate3d(0,0,0)' : 'translate3d(0,100%,0)',
      sheetHidden: sheet ? 'false' : 'true',
      artT: 'scale(' + (playing ? '1' : '0.88') + ')',
      tintBg: mix(TR[cur].bg, BG, 0.55),
      tintO: fx(clamp(1 - sy / 320, 0, 1)),
      barO: fx(clamp((sy - 36) / 40, 0, 1)),
      miniBg: MODE === 'A' ? mix(TR[cur].bg, '#000000', 0.5) : '@GLASS@',
      sheetBg: MODE === 'A' ? mix(TR[cur].bg, BG, 0.8) : BG,
      prog: fx(clamp(ms / (dur * 1000), 0, 1)),
      elapsed: fmt(el),
      remain: '-' + fmt(dur - el),
      playLabel: (playing ? 'Pausar ' : 'Tocar ') + TR[cur].t,
      playSt: swap(!playing),
      pauseSt: swap(playing),
      toggle: () => this.setState({ playing: !playing }),
      likeOut: swap(!liked),
      likeFil: swap(liked),
      likeColor: liked ? '@ACC@' : '@FG@',
      likeLabel: liked ? 'Remover das curtidas' : 'Curtir',
      toggleLike: () => { const n = Object.assign({}, likes); n[cur] = !liked; this.setState({ likes: n }); },
      singBg: sing ? '@ACC@' : '@SURF@',
      singFg: sing ? '@ACCINK@' : '@FG@',
      singLabel: sing ? 'Cantando com você' : 'Cantar junto',
      singPressed: sing ? 'true' : 'false',
      toggleSing: () => this.setState({ sing: !sing }),
      prevTrack: () => this.setState({ cur: (cur + 11) % 12, ms: 0 }),
      nextTrack: () => this.setState({ cur: (cur + 1) % 12, ms: 0 }),
      openSheet: () => this.setState({ sheet: true }),
      closeSheet: () => this.setState({ sheet: false }),
      gDown: gDown, gMove: gMove, gUp: gUp,
      onMove: move, onLeave: leave, onScroll: scroll
    }, tabs);
  }
}
'''

HEAD = '''<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<title>@TITLE@</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
<helmet>
<link href="@FONTLINK@" rel="stylesheet">
<style>
:root{--ease-out:cubic-bezier(.23,1,.32,1);--ease-drawer:cubic-bezier(.32,.72,0,1)}
html{-webkit-tap-highlight-color:transparent;-webkit-text-size-adjust:100%}
body{margin:0;background:@BG@;-webkit-font-smoothing:antialiased;-moz-osx-font-smoothing:grayscale}
button{font:inherit;color:inherit;border:0;background:none;padding:0;cursor:pointer;-webkit-tap-highlight-color:transparent;touch-action:manipulation;-webkit-user-select:none;user-select:none;-webkit-touch-callout:none}
button:focus-visible{outline:2px solid @ACC@;outline-offset:2px}
.press{transition:transform 120ms var(--ease-out),opacity 120ms var(--ease-out),background-color 160ms var(--ease-out)}
.press:active{transform:scale(.97)}
@media (hover:hover) and (pointer:fine){.press:hover{opacity:.88}}
.nosb{scrollbar-width:none;overscroll-behavior:contain}
.nosb::-webkit-scrollbar{display:none}
.cov{container-type:size}
.ell{white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.clamp2{display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}
.mono{font-variant-numeric:tabular-nums}
@keyframes rise{from{opacity:0;transform:translateY(12px)}to{opacity:1;transform:none}}
@keyframes up{from{opacity:0;transform:translateY(28px)}to{opacity:1;transform:none}}
@keyframes eq{0%,100%{transform:scaleY(.3)}50%{transform:scaleY(1)}}
@keyframes fade{from{opacity:0}to{opacity:1}}
.rise{animation:rise 340ms var(--ease-out) backwards;animation-delay:var(--d,0ms)}
.dock{animation:up 420ms var(--ease-drawer) 120ms backwards}
.eqb{display:block;width:3px;height:14px;border-radius:1px;background:@ACC@;transform-origin:50% 100%;animation:eq 900ms ease-in-out infinite}
@media (prefers-reduced-motion:reduce){.rise,.dock{animation:fade 200ms ease backwards}.press:active{transform:none}.eqb{animation:none;transform:scaleY(.6)}}
@media (prefers-reduced-transparency:reduce){.glass{-webkit-backdrop-filter:none!important;backdrop-filter:none!important;background:@SOLID@!important}}
</style>
</helmet>
<div onPointerDown="{{ onMove }}" onPointerMove="{{ onMove }}" onPointerLeave="{{ onLeave }}" onPointerUp="{{ onLeave }}" onPointerCancel="{{ onLeave }}" style="position:relative;width:390px;height:844px;box-sizing:border-box;background:@BG@;color:@FG@;font-family:@FONT@;overflow:hidden;touch-action:pan-y">
<div data-app style="position:absolute;top:0;left:0;width:390px;height:844px;overflow:hidden;background:@BG@;transform:{{ appT }};border-radius:{{ appR }};transform-origin:50% 0;transition:transform 460ms cubic-bezier(.32,.72,0,1), border-radius 460ms cubic-bezier(.32,.72,0,1)">
'''

def build(opt):
    t = TOK[opt]
    body = screen_A() if opt == 'A' else screen_BC()
    html = HEAD + body + miniplayer(t['MODE']) + tabbar(t['MODE']) + '\n</div>\n'
    html += '<div data-scrim onClick="{{ closeSheet }}" aria-hidden="true" style="position:absolute;top:0;left:0;width:390px;height:844px;background:#000;opacity:{{ scrimO }};pointer-events:{{ scrimPE }};transition:opacity 460ms cubic-bezier(.32,.72,0,1);z-index:10"></div>\n'
    html += sheet(t['MODE']) + '\n</div>\n</x-dc>\n'
    html += '<script type="text/x-dc" data-dc-script data-props=\'{"$preview":{"width":390,"height":844}}\'>' + JS + '</script>\n</body>\n</html>\n'
    return sub(html, t)

if __name__ == '__main__':
    for opt in 'ABC':
        path = os.path.join(OUT, f'Opcao{opt}.dc.html')
        open(path, 'w', encoding='utf-8').write(build(opt))
        print(path, os.path.getsize(path))
