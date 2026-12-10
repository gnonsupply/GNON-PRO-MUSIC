# Código-fonte do GNON PRO MUSIC

O app publicado fica na raiz do repositório (`index.html`, `sw.js`, `manifest.webmanifest`).
Esta pasta tem o que gera esse `index.html`.

## O que tem aqui

| Arquivo | Para que serve |
| --- | --- |
| `gen.py`, `gen_app.py`, `gen_real.py` | Geram as telas (Entrar, Início, Estúdio, Cantar, Biblioteca, Feat, Perfil) em `real/*.dc.html` |
| `standalone/runtime.js` | Mini runtime: roda os modelos das telas, rotas e o palco 390 px escalado |
| `standalone/services.js` | Conta local, gravação com microfone, base musical sintetizada (8 estilos), mixagem, biblioteca, player |
| `standalone/build.py` | Junta tudo em um único `dist/index.html` (com a fonte embutida) |
| `standalone/mkicons.js` | Gera os ícones do app |
| `standalone/t*.js` | Testes no navegador (Playwright) |

## Como reconstruir

```bash
cd src
npm install                      # fonte Figtree e Playwright
python3 gen_real.py              # telas -> real/
python3 standalone/build.py      # -> standalone/dist/index.html
cp standalone/dist/index.html ../index.html
```

Se mudar o app, troque o nome do cache em `sw.js` (`gnon-v3` -> `gnon-v4`) e o `VERSION` em `gen_real.py`.

## Testes

```bash
cd src/standalone
mkdir -p shots
npx playwright install chromium
node t8.js     # criar conta, gravar, mixar, biblioteca, publicar, apagar
node t12.js    # editar perfil, foto, Aleatório, Repetir, Cantar junto
node t13.js    # microfone mudo, bloqueado, sem microfone, áudio travado
node t14.js    # mede os 8 estilos de instrumental (pico, volume, DC, equilíbrio)
```
