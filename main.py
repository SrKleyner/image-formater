"""Entry point for Imagen Converter.

Sets DPI awareness on Windows and launches the application.
"""

from __future__ import annotations


def _set_dpi_awareness() -> None:
    """Enable high-DPI awareness on Windows to avoid blurry scaling."""
    import sys

    if sys.platform != "win32":
        return

    try:
        from ctypes import windll  # type: ignore[import-untyped,attr-defined]
        windll.shcore.SetProcessDpiAwareness(1)  # PROCESS_SYSTEM_DPI_AWARE
    except Exception:
        pass  # best-effort — the app still works without it


def main() -> None:
    _set_dpi_awareness()
    from src.app import run
    run()


if __name__ == "__main__":
    main()
