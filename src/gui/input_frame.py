"""InputFrame — file picker, drag-and-drop target, and scrollable file list.

GS-3: supports drag-and-drop via tkinterdnd2 ``DND_FILES``.
"""

from __future__ import annotations

import os
from pathlib import Path
from tkinter import filedialog
from typing import Callable

import customtkinter as ctk


class InputFrame(ctk.CTkFrame):
    """File selection panel with picker button, drop zone, and file list.

    Publishes file list changes via the *on_files_changed* callback.
    """

    # Recognised image extensions (pillow-readable)
    VALID_EXTENSIONS: tuple[str, ...] = (
        ".jpg", ".jpeg", ".jpe", ".jfif",
        ".png", ".apng",
        ".webp",
        ".avif", ".avifs",
    )

    def __init__(
        self,
        master: ctk.CTk | ctk.CTkFrame,
        on_files_changed: Callable[[list[str]], None] | None = None,
        **kwargs: object,
    ) -> None:
        super().__init__(master, **kwargs)

        self._files: list[str] = []
        self._on_files_changed = on_files_changed

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        # --- Drop zone ---
        self._drop_label = ctk.CTkLabel(
            self,
            text="Drag & drop image files here\nor use the button below",
            font=ctk.CTkFont(size=13),
            text_color=("gray50", "gray70"),
            height=60,
            corner_radius=8,
            fg_color=("gray85", "gray20"),
        )
        self._drop_label.grid(row=0, column=0, padx=10, pady=(10, 5), sticky="ew")

        # Register the drop target via tkinterdnd2
        self._setup_drag_drop()

        # --- Picker button ---
        button_row = ctk.CTkFrame(self, fg_color="transparent")
        button_row.grid(row=1, column=0, padx=10, pady=(0, 5), sticky="ew")

        self._add_files_btn = ctk.CTkButton(
            button_row,
            text="Add Files...",
            command=self._on_add_files,
        )
        self._add_files_btn.pack(side="left", padx=(0, 5))

        self._clear_btn = ctk.CTkButton(
            button_row,
            text="Clear All",
            fg_color="transparent",
            border_width=1,
            command=self._on_clear,
        )
        self._clear_btn.pack(side="left")

        self._count_label = ctk.CTkLabel(
            button_row,
            text="0 files",
            font=ctk.CTkFont(size=12),
        )
        self._count_label.pack(side="right")

        # --- Scrollable file list ---
        self._file_list = ctk.CTkScrollableFrame(self, height=180)
        self._file_list.grid(row=2, column=0, padx=10, pady=(0, 10), sticky="nsew")

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    @property
    def files(self) -> list[str]:
        """Current list of selected file paths (read-only copy)."""
        return list(self._files)

    def set_files(self, paths: list[str]) -> None:
        """Replace the entire file list and refresh the display."""
        self._files = []
        self._add_paths(paths)
        self._refresh_list()
        self._notify()

    # ------------------------------------------------------------------
    # Event handlers
    # ------------------------------------------------------------------

    def _on_add_files(self) -> None:
        """Open a file dialog to select image files."""
        paths = filedialog.askopenfilenames(
            title="Select image files",
            filetypes=[
                ("Image files", "*.jpg *.jpeg *.png *.webp *.avif"),
                ("All files", "*.*"),
            ],
        )
        if paths:
            self._add_paths(list(paths))
            self._refresh_list()
            self._notify()

    def _on_clear(self) -> None:
        """Clear all selected files."""
        self._files.clear()
        self._refresh_list()
        self._notify()

    def _on_drop(self, event: object) -> None:
        """Handle tkinterdnd2 drop event.

        The event data is a Tcl string with space-separated, brace-quoted paths.
        """
        raw: str = getattr(event, "data", "")  # type: ignore[union-attr]
        if not raw:
            return
        paths = self._parse_drop_data(raw)
        if paths:
            self._add_paths(paths)
            self._refresh_list()
            self._notify()

    # ------------------------------------------------------------------
    # Internals
    # ------------------------------------------------------------------

    def _setup_drag_drop(self) -> None:
        """Register this widget as a DND_FILES drop target via tkinterdnd2."""
        try:
            from tkinterdnd2 import DND_FILES  # type: ignore[import-untyped]

            self._drop_label.drop_target_register(DND_FILES)
            self._drop_label.dnd_bind("<<Drop>>", self._on_drop)
        except (ImportError, Exception):
            # tkinterdnd2 not available — drag-and-drop is silently disabled
            pass

    @staticmethod
    def _parse_drop_data(raw: str) -> list[str]:
        """Parse tkinterdnd2 drop data into a list of file paths.

        Format: ``{C:/path/file1.png} {C:/path/file2.jpg}``
        """
        import re

        # Match brace-quoted paths
        matches = re.findall(r"\{(.+?)\}", raw)
        return [m for m in matches if os.path.isfile(m)]

    def _add_paths(self, paths: list[str]) -> None:
        """Add new paths, deduplicate, filter by valid extension."""
        existing = set(self._files)
        for p in paths:
            resolved = str(Path(p).resolve())
            ext = Path(resolved).suffix.lower()
            if resolved not in existing and ext in self.VALID_EXTENSIONS:
                self._files.append(resolved)
                existing.add(resolved)

    def _refresh_list(self) -> None:
        """Rebuild the file list display."""
        # Clear existing widgets
        for widget in self._file_list.winfo_children():
            widget.destroy()

        if not self._files:
            placeholder = ctk.CTkLabel(
                self._file_list,
                text="No files selected",
                text_color=("gray50", "gray70"),
            )
            placeholder.pack(pady=20)
        else:
            for path in self._files:
                row = ctk.CTkFrame(self._file_list, fg_color="transparent")
                row.pack(fill="x", padx=5, pady=1)

                name = Path(path).name
                lbl = ctk.CTkLabel(row, text=name, anchor="w")
                lbl.pack(side="left", fill="x", expand=True)

                # Remove button (×)
                rm_btn = ctk.CTkButton(
                    row,
                    text="×",
                    width=28,
                    height=28,
                    fg_color="transparent",
                    text_color=("gray40", "gray60"),
                    hover_color=("gray80", "gray30"),
                    command=lambda p=path: self._remove_file(p),
                )
                rm_btn.pack(side="right", padx=(5, 0))

        self._count_label.configure(text=f"{len(self._files)} file(s)")

    def _remove_file(self, path: str) -> None:
        """Remove a single file from the list."""
        if path in self._files:
            self._files.remove(path)
            self._refresh_list()
            self._notify()

    def _notify(self) -> None:
        """Call the on_files_changed callback if registered."""
        if self._on_files_changed:
            self._on_files_changed(list(self._files))
