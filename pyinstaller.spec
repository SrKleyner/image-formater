# -*- mode: python ; coding: utf-8 -*-
"""PyInstaller spec for Imagen Converter — onefile, windowed GUI application.

Build: pyinstaller pyinstaller.spec
Output: dist/Imagen Converter.exe
"""

from pathlib import Path
import os
import sys

# Project root (where this spec file lives)
_here = Path(os.path.abspath(SPECPATH))

# ---------------------------------------------------------------------------
# CustomTkinter data — themes, assets, Windows-specific widgets
# ---------------------------------------------------------------------------

_ctk_root = None
for _p in sys.path:
    _candidate = Path(_p) / "customtkinter"
    if _candidate.is_dir():
        _ctk_root = _candidate
        break

_ctk_datas: list[tuple[str, str]] = []
if _ctk_root is not None:
    for _sub in ("assets", "windows"):
        _src = _ctk_root / _sub
        if _src.is_dir():
            _ctk_datas.append((str(_src), f"customtkinter/{_sub}"))

# ---------------------------------------------------------------------------
# Hidden imports — ensure these get bundled
# ---------------------------------------------------------------------------

_hidden = [
    "tkinterdnd2",
    "darkdetect",
    # Pillow format plugins (bundled as separate modules)
    "PIL._imaging",
    "PIL._webp",
    "PIL.Image",
    "PIL.ImageFile",
    "PIL.ImageFilter",
    "PIL.ImageOps",
    "PIL.ImageDraw",
    "PIL.ImageStat",
    "PIL.ImageColor",
    # App packages
    "src",
    "src.core",
    "src.core.formats",
    "src.core.options",
    "src.core.converter",
    "src.gui",
    "src.gui.input_frame",
    "src.gui.options_frame",
    "src.gui.progress_frame",
    "src.utils",
    "src.utils.paths",
    "src.utils.app_state",
    "src.batch",
    "src.batch.runner",
    # tkinter
    "tkinter",
    "tkinter.filedialog",
    "tkinter.messagebox",
    "tkinter.ttk",
    "ctypes",
]

# ---------------------------------------------------------------------------
# Block cipher (optional — omit for no encryption)
# ---------------------------------------------------------------------------

block_cipher = None

# ---------------------------------------------------------------------------
# Analysis
# ---------------------------------------------------------------------------

a = Analysis(
    [str(_here / "main.py")],
    pathex=[str(_here)],
    binaries=[],
    datas=_ctk_datas,
    hiddenimports=_hidden,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
)

# ---------------------------------------------------------------------------
# PYZ (compiled bytecode archive)
# ---------------------------------------------------------------------------

pyz = PYZ(a.pure, a.zipped_data)

# ---------------------------------------------------------------------------
# EXE (single-file, no console window)
# ---------------------------------------------------------------------------

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name="Imagen Converter",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,          # --windowed: no terminal on launch
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=None,              # optional — can point to assets/icon.ico
)
