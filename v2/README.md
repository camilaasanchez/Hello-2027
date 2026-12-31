# Hello 2027 V2

O editor e o terminal da primeira versão abrem o Reels. Na revelação, um céu procedural ocupa todo o quadro. Os fogos têm arrasto, gravidade, trilhas luminosas e uma camada de fumaça em diferentes profundidades. O ano surge como luz dentro do raster, com gradação de cor e textura nos traços.

A cena passa por um bitmap intermediário de 360 × 640 e por uma malha monoespaçada de 120 × 160 células. A projeção escolhe os glifos pela luminância e conserva a cor amostrada de cada célula. Uma amostra de pico ajuda a manter trilhas finas. Na revisão de assinatura, `@techwithcamila` é desenhado em SF Mono Semibold a 42 px, em lilás `#CDB4F0`, centralizado abaixo do ano. A região ao redor fica livre de partículas durante a revelação.

## Arquivos

- [Prévia arquivada com assinatura revisada · 540 × 960](../output/archive/hello-2027-v2-assinatura-preview.mp4)
- [Vídeo V2 anterior · 1080 × 1920](../output/hello-2027-v2.mp4)
- [Prévia V2 anterior · 540 × 960](../output/hello-2027-v2-preview.mp4)

Os vídeos são MP4/H.264, a 30 FPS, com duração de 10 segundos e sem faixa de áudio.

## Renderizar no macOS

Execute na raiz do repositório com Python e as ferramentas de linha de comando da Apple já disponíveis.

```sh
python3 v2/render.py --keyframes /tmp/hello-2027-v2-check
python3 v2/render.py preview
python3 v2/render.py final
```

O primeiro comando gera uma folha PPM com oito quadros a 25% da resolução final. O modo `preview` exporta a prévia revisada. O modo `final` exporta o MP4 revisado em resolução final, com nome próprio. A V2 reaproveita o editor e o codificador existentes, e grava apenas arquivos com nomes da V2.
