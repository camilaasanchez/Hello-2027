<div align="center">

🇺🇸 [English](README.md) · 🇧🇷 **Português (Brasil)**

# ✦ Hello, 2027!

**Um novo ano. Uma nova linha de código.**

Uma animação cinematográfica de Ano-Novo criada
com Python, arte ASCII e programação criativa.

![Python](https://img.shields.io/badge/Python-3.9%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)
![macOS](https://img.shields.io/badge/macOS-Native-181717?style=for-the-badge&logo=apple&logoColor=white)
![Creative Coding](https://img.shields.io/badge/Creative-Coding-A78BFA?style=for-the-badge)
![Dependencies](https://img.shields.io/badge/Dependencies-Zero-A78BFA?style=for-the-badge)

[Sobre](#sobre) · [Demonstração](#demonstração) · [Recursos](#recursos) · [Primeiros Passos](#primeiros-passos) · [Arquitetura](#arquitetura) · [Personalização](#personalização)

</div>

---

## Sobre

E se a linha de código mais icônica da programação
se transformasse em uma celebração de Ano-Novo?

```python
print("Hello, World!")
```

Alguns backspaces depois...

```python
print("Hello, 2027!")
```

O código é executado. O terminal ganha vida.
Fogos de artifício em ASCII iluminam a tela,
transformando caracteres em uma celebração
de um novo começo.

**Hello, 2027!** é um experimento de programação
criativa do **Tech with Camila**, explorando a
interseção entre programação, animação generativa
e narrativa visual.

Cada quadro é gerado programaticamente.

> Sem editores de vídeo. Sem pacotes Python
> de terceiros. Apenas código.

## Demonstração

<div align="center">

![Animação Hello, 2027! com fogos coloridos em ASCII](assets/hello-2027-v2-preview.gif)

</div>

## Recursos

- Animação procedural quadro a quadro.
- Editor Python e terminal simulados.
- Sequências de digitação e backspace.
- Fogos ASCII com física de partículas e gravidade.
- Convergência de partículas em tipografia.
- Renderização determinística com semente fixa.
- Codificação de vídeo H.264 nativa.
- Zero dependências Python de terceiros.
- Exportação em duas resoluções.

## Primeiros Passos

### Requisitos

- macOS
- Python 3.9+
- Apple Command Line Tools
- Compilador Swift (`swiftc`)

Verifique seu ambiente:

```bash
python3 --version
command -v swiftc
```

### Instalação

```bash
git clone -b Principal https://github.com/camilaasanchez/Hello-2027.git
cd Hello-2027
```

### Renderização

```bash
# Prévia de meia resolução
python3 main.py preview

# Vídeo vertical em qualidade máxima
python3 main.py final

# Renderizar ambas as versões
python3 main.py
```

> Não é necessário executar `pip install`.

O projeto utiliza frameworks nativos do macOS
e compila um adaptador temporário de vídeo
em Swift durante a renderização.

## Arquitetura

```text
Hello-2027/
├── main.py
├── animation.py
├── fireworks.py
├── ascii_art.py
├── config.py
├── output/
│   ├── hello-2027.mp4
│   └── hello-2027-preview.mp4
├── README.md
└── README.pt-BR.md
```

| Módulo | Responsabilidade |
| :--- | :--- |
| `main.py` | Renderização e codificação de vídeo |
| `animation.py` | Editor, terminal e linha do tempo |
| `fireworks.py` | Física de partículas e explosões |
| `ascii_art.py` | Matrizes de caracteres e destinos tipográficos |
| `config.py` | Paleta de cores, dimensões e temporização |

### Pipeline de Renderização

```mermaid
flowchart TD
    A[Linha do tempo Python] --> B[Motor de animação]
    B --> C[Sistema de partículas ASCII]
    B --> D[Editor e terminal]
    C --> E[Composição dos quadros]
    D --> E
    E --> F[Renderização nativa macOS]
    F --> G[Codificador AVFoundation]
    G --> H[Vídeo MP4]
```

Cada quadro é calculado a partir do seu próprio
instante de tempo, mantendo a consistência entre
a prévia e a renderização final.

## Stack Tecnológica

| Tecnologia | Finalidade |
| :--- | :--- |
| Python | Animação e simulação |
| Swift | Adaptador nativo de vídeo |
| CoreGraphics | Composição dos quadros |
| CoreText | Renderização tipográfica |
| AVFoundation | Codificação de vídeo |
| Menlo | Tipografia monoespaçada do sistema |

## Personalização

| Personalizar | Arquivo |
| :--- | :--- |
| Cores e dimensões | `config.py` |
| Digitação e temporização | `animation.py` |
| Fogos e comportamento das partículas | `fireworks.py` |
| Texto final e formas dos caracteres | `ascii_art.py` |
| Renderização e exportação | `main.py` |

## Autora

<div align="center">

### Camila Sanchez

**Tech with Camila · Feito no Brasil 🇧🇷**

Tecnologia, programação criativa e experiências digitais.

[![GitHub](https://img.shields.io/badge/GitHub-camilaasanchez-181717?style=for-the-badge&logo=github&logoColor=white)](https://github.com/camilaasanchez)

Se este projeto te inspirou, considere deixar uma ⭐.

</div>

---

<div align="center">

**Feito com Python, curiosidade e um pouquinho de magia ASCII.**

`print("Hello, 2027!")`

Que venha mais um ano criando coisas incríveis. 💜

</div>
