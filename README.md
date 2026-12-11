# GNON PRO MUSIC

Sua voz. Suas músicas. Seus feats.

App web instalável (PWA). Crie uma conta, cante com uma base no estilo escolhido e o app cria a faixa com a sua voz.

- Abrir: `index.html` (ou o endereço do GitHub Pages deste repositório).
- Instalar: no Chrome/Edge, ícone de instalar na barra de endereço. No iPhone: Compartilhar > Adicionar à Tela de Início.
- Contas e faixas ficam só no aparelho. A gravação nunca sai do aparelho.

## Levar para o FL Studio

Aba **Criar** > **Levar para o FL Studio**:

- **Pacote ZIP**: instrumental pronto (WAV), bateria, baixo e acordes separados, arquivo MIDI e passo a passo. Escolha estilo, tom, andamento e tamanho.
- **Áudio para MIDI**: converte uma gravação (voz, assobio, instrumento) em notas MIDI, no próprio aparelho, com [Basic Pitch](https://github.com/spotify/basic-pitch) (Spotify, Apache 2.0). Precisa do app aberto por um endereço (GitHub Pages ou servidor local), não pelo arquivo solto.
- Ainda não existe: separar instrumental, voz principal e vozes de apoio, nem criar músicas com vozes importadas. Isso pede processamento pesado e entra junto com o plugin para DAW.

## Desenvolvimento

O código-fonte está em [`src/`](src/README.md) (telas, serviços de áudio, build e testes).
