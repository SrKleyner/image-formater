# Imagen Converter

A desktop image format converter built with Python, CustomTkinter, and Pillow.
Convert single files or entire folders between AVIF, WebP, PNG, and JPEG — with
drag-and-drop, quality control, and a modern dark/light UI.

![Python](https://img.shields.io/badge/python-3.12+-blue.svg)
![License](https://img.shields.io/badge/license-MIT-green.svg)
![Platform](https://img.shields.io/badge/platform-Windows-lightgrey.svg)

---

## Features

| Feature | Description |
|----|----|
| **Multi-format support** | AVIF, WebP, PNG, JPEG (input and output) |
| **Single conversion** | Pick one file, choose format and quality, convert |
| **Batch conversion** | Drop a folder — convert every image in one pass |
| **Mirror mode** | Preserve directory structure when batch-converting |
| **Drag & drop** | Drop files or folders directly onto the window |
| **Quality control** | Slider 1–100 for lossy formats (AVIF, WebP, JPEG) |
| **Dark / Light mode** | Auto-detects system theme; manual override available |
| **Resumable UI** | Remembers your last format, quality, and output folder |
| **Error resilience** | Corrupt files are skipped in batch; disk-full errors reported per file |
| **Cancel anytime** | Stop a running batch — already-converted files are kept |

---

## Supported Formats

| Format | Extension | Read | Write | Quality control | Notes |
|--------|-----------|------|-------|----------------|-------|
| AVIF | `.avif` | ✅ | ✅ | Yes | Requires Pillow ≥ 12.0 (native encoder) |
| WebP | `.webp` | ✅ | ✅ | Yes | Lossy by default |
| PNG | `.png` | ✅ | ✅ | No (lossless) | Quality slider disabled when PNG is target |
| JPEG | `.jpg` `.jpeg` | ✅ | ✅ | Yes | Both extensions treated as one format |

> **AVIF runtime probe**: If the encoder is unavailable (e.g., missing DLL),
> AVIF is hidden from the format dropdown. The app starts normally with the
> remaining three formats.

---

## Installation

### Prerequisites

- **Python 3.12 or later** (tested on 3.14.3)
- Windows 10 / 11 (the GUI uses tkinter, which ships with standard Python on Windows)
- Git (optional, for cloning)

### From source (recommended for development)

```bash
# Clone the repo
git clone https://github.com/gentleman-programming/imagen-converter.git
cd imagen-converter

# Create and activate a virtual environment
python -m venv .venv
.venv\Scripts\activate    # Windows PowerShell / CMD

# Install dependencies
pip install -r requirements.txt

# Optional: install dev tools (pytest, coverage)
pip install -e ".[dev]"
```

### Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| Pillow | ≥ 12.0 | Image read / write / conversion |
| customtkinter | ≥ 6.0 | Modern themed tkinter widgets |
| tkinterdnd2 | ≥ 0.4 | Windows drag-and-drop support |
| darkdetect | ≥ 0.8 | System theme detection |

All dependencies are listed in `requirements.txt` and `pyproject.toml`.

---

## Usage

### Run from source

```bash
python main.py
```

This launches the GUI window. No arguments needed.

### Use the pre-built .exe

Download `Imagen Converter.exe` from the [Releases](https://github.com/gentleman-programming/imagen-converter/releases) page (or build it yourself — see below).

Double-click the `.exe` to launch. No Python installation required. The first
launch may take a few seconds while the self-extracting archive unpacks.

### How to convert

**Single file** (Single tab):
1. Click **Browse** or drag a file into the drop zone.
2. Choose a target format from the dropdown (AVIF / WebP / PNG / JPEG).
3. Adjust quality with the slider (disabled for PNG).
4. Click **Convert**.

**Batch folder** (Batch tab):
1. Click **Browse** or drag a folder into the drop zone.
2. Choose a target format and quality.
3. Select output mode:
   - **Single folder** — all outputs go into one flat directory.
   - **Mirror structure** — subfolders are recreated in the output directory.
4. Click **Convert All**.

**App state**: Your last format, quality, output folder, and theme are saved
automatically and restored on the next launch.

---

## Building the .exe

Build a standalone Windows executable with PyInstaller:

```bash
# Install PyInstaller
pip install pyinstaller

# Build
pyinstaller pyinstaller.spec
```

The output appears in `dist/Imagen Converter.exe` (~19 MB, self-contained).

### What the spec does

- `--onefile` — single `.exe` with no auxiliary files.
- `--windowed` — no console window on launch.
- Hidden imports bundled: `tkinterdnd2`, `customtkinter`, `darkdetect`, all
  Pillow format plugins (`_webp`, `Image`, `ImageDraw`, `ImageFilter`, etc.).
- CustomTkinter themes and assets are included as data.

### Troubleshooting the build

| Symptom | Fix |
|---------|-----|
| `ImportError: tkinterdnd2` in the .exe | Ensure the spec lists `tkinterdnd2` under `hiddenimports` and `pathex` points to the project root. |
| Missing AVIF / WebP encoder at runtime | Pillow ≥ 12.0 ships the native encoders. If AVIF probe fails, the app hides it gracefully — no crash. |
| `.exe` too large | Run with `strip=True` in the spec and/or add UPX to your PATH. |
| Windows Defender flags the .exe | This is a false positive caused by PyInstaller's self-extracting archive. You can build from source or add a Defender exclusion. |

---

## Development

```bash
# Run all tests (unit + integration)
pytest

# With coverage
pytest --cov=src --cov-report=term-missing

# Watch mode (requires pytest-watch)
ptw
```

Tests are split into:
- `tests/unit/` — format registry, options, paths, converter, batch runner, app state
- `tests/integration/` — end-to-end batch conversion with real temp images

---

## Project Structure

```
imagen-converter/
├── main.py              # Entry point (DPI awareness + app launch)
├── pyinstaller.spec     # PyInstaller build definition
├── requirements.txt     # Runtime dependencies
├── pyproject.toml       # Project metadata + tool config
├── README.md            # This file
├── src/
│   ├── app.py           # Root window, tabs, queue drain loop
│   ├── core/            # Pillow layer (the ONLY PIL import)
│   │   ├── formats.py   # FormatInfo + FormatRegistry
│   │   ├── options.py   # ConversionOptions frozen dataclass
│   │   └── converter.py # convert_one() + error hierarchy
│   ├── gui/             # CustomTkinter frames (never import PIL)
│   │   ├── input_frame.py
│   │   ├── options_frame.py
│   │   └── progress_frame.py
│   ├── batch/           # Threaded batch runner
│   │   └── runner.py    # BatchRunner (Thread + Queue)
│   └── utils/
│       ├── app_state.py # Theme/dir/format persistence (JSON)
│       └── paths.py     # resolve_output_path() dedup logic
└── tests/
    ├── unit/            # Per-module unit tests
    └── integration/     # End-to-end batch tests
```

---

## License

MIT — see [LICENSE](LICENSE) (or [pyproject.toml](pyproject.toml) `license` field).

---

## Acknowledgments

- [Pillow](https://python-pillow.org/) — Python Imaging Library fork
- [CustomTkinter](https://customtkinter.tomschimansky.com/) — modern themed tkinter widgets
- [tkinterdnd2](https://github.com/pmgagne/tkinterdnd2) — Windows drag-and-drop for tkinter
- [darkdetect](https://github.com/albertosottile/darkdetect) — cross-platform dark mode detection
- [PyInstaller](https://pyinstaller.org/) — Python-to-EXE bundler
