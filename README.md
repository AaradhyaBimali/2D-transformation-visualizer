# 2D Transformation Visualizer

An interactive pygame application that visualizes 2D affine transformations on
shapes using homogeneous coordinates and 3×3 transformation matrices.

## Features

- Translate, rotate, scale, shear, and reflect shapes
- Triangle, square, ellipse, pentagon, and circle presets
- Custom polygon input
- Optional transformation matrix and grid overlays
- Reset to the original shape at any time

## Controls

| Key / input | Action |
|---|---|
| Arrow keys | Translate (prompts for distance) |
| `R` | Rotate (prompts for angle) |
| `V` | Scale (prompts for factor) |
| `H` | Shear (prompts for factor) |
| `F` then `X` / `Y` / `O` | Reflect across X-axis / Y-axis / origin |
| `Space` | Reset shape |
| `M` | Toggle matrix display |
| `G` | Toggle grid |
| `T` `S` `E` `P` `C` | Switch shape |
| `I` | Enter custom vertices |
| `?` | Show help |
| `Esc` | Exit |

## Requirements

```bash
python3 -m pip install -r requirements.txt
```

## Run

```bash
python3 main.py
```

## Project structure

| File | Purpose |
|---|---|
| `main.py` | Application entry point and event loop |
| `renderer.py` | Drawing and color helpers |
| `shape.py` | Shape definitions and vertices |
| `transform.py` | Transformation matrices and composition |

## License

MIT
