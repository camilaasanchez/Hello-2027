# Hello 2027

Animação de Ano-Novo para o **Tech with Camila**. Um editor Python digita `print("Hello, World!")`, troca `World!` por `2027!` com backspaces e executa o arquivo em um terminal simulado. Fogos de caracteres ASCII sobem, explodem e formam `Hello,` acima de um grande `2027`.

## Vídeos

| Arquivo | Resolução | Formato |
| --- | --- | --- |
| [Reels final](output/hello-2027.mp4) | 1080 × 1920 | MP4, H.264 |
| [Prévia](output/hello-2027-preview.mp4) | 540 × 960 | MP4, H.264 |

Ambos têm 300 quadros a 30 FPS, duração de 10 segundos e nenhuma faixa de áudio.

## Renderização

O projeto usa Python 3.9+ e os frameworks CoreGraphics, CoreText e AVFoundation do macOS. O compilador `swiftc` das ferramentas de linha de comando da Apple compila um adaptador temporário de vídeo. A linha do tempo, a simulação e o desenho quadro a quadro são executados em Python. A tipografia Menlo vem do sistema.

Confira os recursos locais com `python3 --version` e `command -v swiftc`. O projeto não tem pacotes Python de terceiros e não instala programas.

```sh
python3 main.py preview  # prévia de meia resolução
python3 main.py final    # vídeo vertical 1080 × 1920
python3 main.py          # exporta os dois arquivos
```

## Código

- `main.py` renderiza os quadros e os envia ao codificador H.264.
- `animation.py` desenha a interface e controla as batidas de digitação, backspace e terminal.
- `fireworks.py` define os lançamentos, as explosões com gravidade, a convergência e o desaparecimento dos rastros. A semente fixa produz a mesma sequência a cada render.
- `ascii_art.py` define as matrizes dos algarismos e as posições dos glifos do título.
- `config.py` centraliza a paleta, o formato e as principais marcações de tempo.

Para reutilizar a base, ajuste as batidas em `animation.py`, as origens e velocidades em `fireworks.py` e os destinos em `ascii_art.py`. Cada quadro é calculado a partir do seu tempo, inclusive na prévia.
