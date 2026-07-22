"""OptionsFrame — format selector, quality slider, output folder, batch mode.

FR-1: format selector is driven by FormatRegistry (4 formats).
CO-1: quality slider 1–100, default 85.
CO-2: quality slider disabled for lossless formats (PNG).
"""

from __future__ import annotations

from pathlib import Path
from tkinter import filedialog
from typing import Callable

import customtkinter as ctk

from src.core.formats import FormatInfo, FormatRegistry


class OptionsFrame(ctk.CTkFrame):
    """Conversion options panel.

    Publishes changes via *on_options_changed* callback.
    """

    def __init__(
        self,
        master: ctk.CTk | ctk.CTkFrame,
        registry: FormatRegistry | None = None,
        on_options_changed: Callable[[], None] | None = None,
        **kwargs: object,
    ) -> None:
        super().__init__(master, **kwargs)

        self._registry = registry or FormatRegistry(avif_available=True)
        self._on_options_changed = on_options_changed
        self._current_format: FormatInfo | None = None

        self.grid_columnconfigure(0, weight=1)

        # --- Format selector (FR-1) ---
        self._build_format_selector()
        # --- Quality slider (CO-1) ---
        self._build_quality_slider()
        # --- Output folder ---
        self._build_output_folder()
        # --- Batch mode ---
        self._build_batch_mode()

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    @property
    def selected_format_id(self) -> str:
        """Canonical format id (e.g. "JPG", "WEBP")."""
        if self._current_format:
            return self._current_format.canonical_id
        return self._format_ids[0] if self._format_ids else "JPG"

    @property
    def selected_format_info(self) -> FormatInfo | None:
        """Full ``FormatInfo`` for the selected output format."""
        return self._current_format

    @property
    def quality(self) -> int:
        """Current quality slider value (1–100)."""
        return int(self._quality_slider.get())

    @quality.setter
    def quality(self, value: int) -> None:
        self._quality_slider.set(value)

    @property
    def output_dir(self) -> str:
        """Selected output directory path."""
        return self._output_dir_var.get()

    @output_dir.setter
    def output_dir(self, value: str) -> None:
        self._output_dir_var.set(value)

    @property
    def batch_mode(self) -> str:
        """Output mode: ``"single"`` or ``"mirror"``."""
        return "mirror" if self._mode_var.get() == "mirror" else "single"

    @batch_mode.setter
    def batch_mode(self, value: str) -> None:
        self._mode_var.set(value if value in ("single", "mirror") else "single")

    def populate_from_state(self, last_format: str, last_quality: int,
                            last_output_dir: str, batch_mode: str) -> None:
        """Restore options from persisted AppState."""
        # Format
        fmt_ids = [f.canonical_id for f in self._registry.list_available()]
        if last_format in fmt_ids:
            idx = fmt_ids.index(last_format)
            self._format_combo.set(self._format_labels[idx])
        # Quality
        self._quality_slider.set(last_quality)
        self._quality_label.configure(text=f"Quality: {last_quality}")
        # Output dir
        if last_output_dir:
            self._output_dir_var.set(last_output_dir)
        # Batch mode
        if batch_mode in ("single", "mirror"):
            self._mode_var.set(batch_mode)

    # ------------------------------------------------------------------
    # Builders
    # ------------------------------------------------------------------

    def _build_format_selector(self) -> None:
        """FR-1: format CTkComboBox driven by FormatRegistry."""
        header = ctk.CTkLabel(self, text="Output Format", font=ctk.CTkFont(weight="bold"))
        header.grid(row=0, column=0, padx=10, pady=(10, 2), sticky="w")

        formats = self._registry.list_available()
        self._format_ids = [f.canonical_id for f in formats]
        self._format_labels = [f.label for f in formats]

        self._format_combo = ctk.CTkComboBox(
            self,
            values=self._format_labels,
            command=self._on_format_changed,
        )
        self._format_combo.grid(row=1, column=0, padx=10, pady=(0, 5), sticky="ew")

        # Default to first format
        if self._format_labels:
            self._format_combo.set(self._format_labels[0])
            self._current_format = formats[0]

    def _build_quality_slider(self) -> None:
        """CO-1: quality slider 1–100, default 85."""
        header = ctk.CTkLabel(self, text="Quality", font=ctk.CTkFont(weight="bold"))
        header.grid(row=2, column=0, padx=10, pady=(10, 2), sticky="w")

        slider_row = ctk.CTkFrame(self, fg_color="transparent")
        slider_row.grid(row=3, column=0, padx=10, pady=(0, 5), sticky="ew")
        slider_row.grid_columnconfigure(0, weight=1)

        self._quality_slider = ctk.CTkSlider(
            slider_row,
            from_=1,
            to=100,
            number_of_steps=99,
            command=self._on_quality_changed,
        )
        self._quality_slider.set(85)
        self._quality_slider.grid(row=0, column=0, padx=(0, 10), sticky="ew")

        self._quality_label = ctk.CTkLabel(slider_row, text="Quality: 85", width=100)
        self._quality_label.grid(row=0, column=1)

    def _build_output_folder(self) -> None:
        """Output directory selector."""
        header = ctk.CTkLabel(self, text="Output Folder", font=ctk.CTkFont(weight="bold"))
        header.grid(row=4, column=0, padx=10, pady=(10, 2), sticky="w")

        folder_row = ctk.CTkFrame(self, fg_color="transparent")
        folder_row.grid(row=5, column=0, padx=10, pady=(0, 5), sticky="ew")
        folder_row.grid_columnconfigure(0, weight=1)

        self._output_dir_var = ctk.StringVar(value="")
        self._output_entry = ctk.CTkEntry(
            folder_row,
            textvariable=self._output_dir_var,
            placeholder_text="Select output directory...",
        )
        self._output_entry.grid(row=0, column=0, padx=(0, 5), sticky="ew")

        self._browse_btn = ctk.CTkButton(
            folder_row,
            text="Browse...",
            width=80,
            command=self._on_browse_output,
        )
        self._browse_btn.grid(row=0, column=1)

    def _build_batch_mode(self) -> None:
        """Batch organisation radio buttons."""
        header = ctk.CTkLabel(self, text="Output Organisation", font=ctk.CTkFont(weight="bold"))
        header.grid(row=6, column=0, padx=10, pady=(10, 2), sticky="w")

        self._mode_var = ctk.StringVar(value="single")

        radio_row = ctk.CTkFrame(self, fg_color="transparent")
        radio_row.grid(row=7, column=0, padx=10, pady=(0, 10), sticky="ew")

        self._single_radio = ctk.CTkRadioButton(
            radio_row,
            text="Single folder (flat)",
            variable=self._mode_var,
            value="single",
            command=self._on_mode_changed,
        )
        self._single_radio.pack(anchor="w", pady=2)

        self._mirror_radio = ctk.CTkRadioButton(
            radio_row,
            text="Preserve folder structure (mirror)",
            variable=self._mode_var,
            value="mirror",
            command=self._on_mode_changed,
        )
        self._mirror_radio.pack(anchor="w", pady=2)

    # ------------------------------------------------------------------
    # Event handlers
    # ------------------------------------------------------------------

    def _on_format_changed(self, choice: str) -> None:
        """Update current_format and disable quality slider for lossless."""
        idx = self._format_labels.index(choice) if choice in self._format_labels else 0
        formats = self._registry.list_available()
        if idx < len(formats):
            self._current_format = formats[idx]

            # CO-2: disable quality for lossless formats (PNG)
            if self._current_format and not self._current_format.supports_quality:
                self._quality_slider.configure(state="disabled")
                self._quality_label.configure(text="Quality: N/A (lossless)")
            else:
                self._quality_slider.configure(state="normal")
                self._quality_label.configure(
                    text=f"Quality: {int(self._quality_slider.get())}"
                )

        self._notify()

    def _on_quality_changed(self, value: float) -> None:
        """CO-1: update quality label on slider drag."""
        self._quality_label.configure(text=f"Quality: {int(value)}")
        self._notify()

    def _on_browse_output(self) -> None:
        """Open directory picker dialog."""
        path = filedialog.askdirectory(title="Select output directory")
        if path:
            self._output_dir_var.set(str(Path(path).resolve()))
            self._notify()

    def _on_mode_changed(self) -> None:
        self._notify()

    def _notify(self) -> None:
        if self._on_options_changed:
            self._on_options_changed()
