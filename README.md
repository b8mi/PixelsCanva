# Pixel Canvas

A small pixel-art editor built with Python and Tkinter. Draw on a pixel grid, customize colors, resize the canvas, and export artwork as PNG.

## Features

- Adjustable canvas from 1 × 1 to 128 × 128
- Zoom controls and scrollable workspace
- Brush, eraser, bucket fill, and color picker
- Preset palette, custom hex colors, and color chooser
- Keyboard shortcuts
- PNG export at native pixel dimensions

A 16 × 16 canvas exports as a 16 × 16 PNG.

## Requirements

- Python 3.10+
- Tkinter
- Pillow

## Setup

```bash
python -m pip install -r requirements.txt
python main.py
```

## Shortcuts

| Key | Action |
| --- | --- |
| `B` | Brush |
| `E` | Eraser |
| `G` | Bucket fill |
| `I` | Color picker |
| `Ctrl + N` | Clear canvas |
| `Ctrl + S` | Save as PNG |
