# Pixel Canvas

A small pixel-art editor built with Python and Tkinter. Draw directly on a pixel grid, pick colors, resize the canvas, and export your artwork as a PNG.

## Features

- Brush, eraser, bucket fill, and color picker
- Preset palette, custom hex colors, and a color chooser
- Adjustable canvas dimensions from 1 × 1 to 128 × 128
- Zoom controls and scrollable workspace
- PNG export at the canvas's native pixel dimensions
- Keyboard shortcuts for the main tools

## Requirements

- Python 3.10+
- Tkinter
- Pillow

## Install

```bash
python -m pip install -r requirements.txt
```

## Run

```bash
python main.py
```

## Shortcuts

| Key | Action |
| --- | --- |
| `B` | Brush |
| `E` | Eraser |
| `G` | Bucket fill |
| `I` | Color picker |
| `Ctrl + S` | Save as PNG |
| `Ctrl + N` | Clear canvas |

Each square on the workspace is one pixel in the exported PNG. For example, a 16 × 16 canvas exports as a 16 × 16 image.
