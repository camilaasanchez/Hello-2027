<div align="center">

🇺🇸 **English** · 🇧🇷 [Português (Brasil)](README.pt-BR.md)

# ✦ Hello, 2027!

**A new year. A new line of code.**

A cinematic New Year's animation powered by Python,
ASCII art and creative coding.

![Python](https://img.shields.io/badge/Python-3.9%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)
![macOS](https://img.shields.io/badge/macOS-Native-181717?style=for-the-badge&logo=apple&logoColor=white)
![Creative Coding](https://img.shields.io/badge/Creative-Coding-A78BFA?style=for-the-badge)
![Dependencies](https://img.shields.io/badge/Dependencies-Zero-A78BFA?style=for-the-badge)

[About](#about) · [Showcase](#showcase) · [Features](#features) · [Getting Started](#getting-started) · [Architecture](#architecture) · [Customization](#customization)

</div>

---

## About

What if the most iconic line in programming became a
New Year's celebration?

```python
print("Hello, World!")
```

A few backspaces later...

```python
print("Hello, 2027!")
```

The code runs. The terminal comes alive.
ASCII fireworks light up the screen, transforming
characters into a celebration of a new beginning.

**Hello, 2027!** is a creative coding experiment by
**Tech with Camila**, exploring the intersection of
programming, generative motion and visual storytelling.

Every frame is generated programmatically.

> No video editing software. No third-party Python
> packages. Just code.

## Showcase

<div align="center">

![Hello, 2027! animation with colorful ASCII fireworks](output/hello-2027-v2-preview.gif)

</div>

## Features

- Procedural frame-by-frame animation.
- Simulated Python editor and terminal.
- Typing and backspace sequences.
- ASCII fireworks with particle physics and gravity.
- Particle convergence into typography.
- Deterministic rendering using a fixed seed.
- Native H.264 video encoding.
- Zero third-party Python dependencies.
- Dual-resolution export.

## Getting Started

### Requirements

- macOS
- Python 3.9+
- Apple Command Line Tools
- Swift compiler (`swiftc`)

Verify your environment:

```bash
python3 --version
command -v swiftc
```

### Installation

```bash
git clone -b Principal https://github.com/camilaasanchez/Hello-2027.git
cd Hello-2027
```

### Render

```bash
# Lightweight preview
python3 main.py preview

# Full-quality vertical video
python3 main.py final

# Render both versions
python3 main.py
```

> No `pip install` required.

The project uses native macOS frameworks and compiles
a temporary Swift video adapter during rendering.

## Architecture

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

| Module | Responsibility |
| :--- | :--- |
| `main.py` | Frame rendering and video encoding |
| `animation.py` | Editor, terminal and animation timeline |
| `fireworks.py` | Particle physics and explosions |
| `ascii_art.py` | Character matrices and typography targets |
| `config.py` | Color palette, dimensions and timing |

### Rendering Pipeline

```mermaid
flowchart TD
    A[Python Timeline] --> B[Animation Engine]
    B --> C[ASCII Particle System]
    B --> D[Editor and Terminal]
    C --> E[Frame Composition]
    D --> E
    E --> F[Native macOS Rendering]
    F --> G[AVFoundation Encoder]
    G --> H[MP4 Video]
```

Each frame is evaluated from its own timestamp,
keeping preview and final renders consistent.

## Tech Stack

| Technology | Purpose |
| :--- | :--- |
| Python | Animation and simulation |
| Swift | Native video adapter |
| CoreGraphics | Frame composition |
| CoreText | Typography rendering |
| AVFoundation | Video encoding |
| Menlo | Monospaced system typography |

## Customization

| Customize | File |
| :--- | :--- |
| Colors and dimensions | `config.py` |
| Typing sequence and timing | `animation.py` |
| Fireworks and particle behavior | `fireworks.py` |
| Final text and character shapes | `ascii_art.py` |
| Rendering and export | `main.py` |

## Author

<div align="center">

### Camila Sanchez

**Tech with Camila · Built in Brazil 🇧🇷**

Technology, creative coding and digital experiences.

[![GitHub](https://img.shields.io/badge/GitHub-camilaasanchez-181717?style=for-the-badge&logo=github&logoColor=white)](https://github.com/camilaasanchez)

If this project inspired you, consider leaving a ⭐.

</div>

---

<div align="center">

**Made with Python, curiosity and a little bit of ASCII magic.**

`print("Hello, 2027!")`

Here's to another year of building cool things. 💜

</div>
