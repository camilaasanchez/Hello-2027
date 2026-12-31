# Hello 2027 V2

O editor e o terminal da primeira versão abrem o Reels. Na revelação, um céu procedural ocupa todo o quadro. Os fogos têm arrasto, gravidade, trilhas luminosas e uma camada de fumaça em diferentes profundidades. O ano surge como luz dentro do raster, com gradação de cor e textura nos traços.

A cena passa por um bitmap intermediário de 360 × 640 no formato 9:16 e de 360 × 450 no formato 4:5. A projeção escolhe os glifos pela luminância e conserva a cor amostrada de cada célula. Uma amostra de pico ajuda a manter trilhas finas. A assinatura `@techwithcamila` é desenhada em SF Mono Semibold a 42 px, em lilás `#CDB4F0`, centralizada abaixo do ano. A região ao redor fica livre de partículas durante a revelação.

## Arquivos

- [Reels e TikTok · 1080 × 1920](../output/hello_2027_reels.mp4)
- [Feed e X · 1080 × 1350](../output/hello_2027_feed.mp4)
- [Prévia comparativa dos dois formatos](../output/hello_2027_comparativo.png)
- [Prévia arquivada com assinatura revisada · 540 × 960](../output/archive/hello-2027-v2-assinatura-preview.mp4)
- [Vídeo V2 anterior · 1080 × 1920](../output/hello-2027-v2.mp4)
- [Prévia V2 anterior · 540 × 960](../output/hello-2027-v2-preview.mp4)

Os vídeos são MP4/H.264, a 30 FPS, com duração de 10 segundos e sem faixa de áudio.

## Renderizar no macOS

Execute na raiz do repositório com Python e as ferramentas de linha de comando da Apple já disponíveis.

```sh
python3 v2/render.py
```

Uma execução gera os formatos 9:16 e 4:5 em `output/`. A composição 4:5 tem posições próprias para editor, terminal, fogos, ano e assinatura. A pasta é ignorada pelo Git, e exportações que já existem são preservadas.

Use `reels` ou `feed` para exportar apenas um dos formatos. Os modos `preview` e `final` mantêm os nomes da revisão de assinatura em 9:16. A opção `--keyframes /tmp/hello-2027-v2-check` gera uma folha PPM com os quadros de teste do 9:16.
