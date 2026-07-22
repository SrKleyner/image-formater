"""ProgressFrame — progress bar, counter, filename, log, and cancel button.

PF-1: determinate progress bar.
PF-2: N/M counter.
PF-3: current filename display.
PF-4: reset on completion or cancel.
"""

from __future__ import annotations

import datetime
import queue
from typing import Callable

import customtkinter as ctk

from src.batch.runner import ProgressEvent


class ProgressFrame(ctk.CTkFrame):
    """Conversion progress panel with bar, counter, log, and cancel."""

    def __init__(
        self,
        master: ctk.CTk | ctk.CTkFrame,
        on_cancel: Callable[[], None] | None = None,
        **kwargs: object,
    ) -> None:
        super().__init__(master, **kwargs)

        self._on_cancel = on_cancel
        self._total_files = 0

        self.grid_columnconfigure(0, weight=1)

        # --- Progress bar (PF-1) ---
        self._progress_bar = ctk.CTkProgressBar(self)
        self._progress_bar.grid(row=0, column=0, padx=10, pady=(10, 5), sticky="ew")
        self._progress_bar.set(0)

        # --- Counter + filename row (PF-2, PF-3) ---
        info_row = ctk.CTkFrame(self, fg_color="transparent")
        info_row.grid(row=1, column=0, padx=10, pady=(0, 5), sticky="ew")

        self._counter_label = ctk.CTkLabel(
            info_row,
            text="0 / 0",
            font=ctk.CTkFont(size=13),
        )
        self._counter_label.pack(side="left")

        self._filename_label = ctk.CTkLabel(
            info_row,
            text="",
            font=ctk.CTkFont(size=11),
            text_color=("gray50", "gray70"),
        )
        self._filename_label.pack(side="right")

        # --- Log textbox ---
        self._log = ctk.CTkTextbox(self, height=120, font=ctk.CTkFont(size=11))
        self._log.grid(row=2, column=0, padx=10, pady=(0, 5), sticky="ew")
        self._log.configure(state="disabled")

        # --- Cancel button ---
        self._cancel_btn = ctk.CTkButton(
            self,
            text="Cancel",
            fg_color="#B91C1C",  # red-700
            hover_color="#991B1B",  # red-800
            command=self._on_cancel_clicked,
            state="disabled",
        )
        self._cancel_btn.grid(row=3, column=0, padx=10, pady=(0, 10), sticky="ew")

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def process_event(self, event: ProgressEvent) -> None:
        """Apply a progress event to the UI widgets."""
        if event.kind == "file_started":
            self._on_file_started(event)
        elif event.kind == "file_completed":
            self._on_file_completed(event)
        elif event.kind == "file_failed":
            self._on_file_failed(event)
        elif event.kind in ("batch_completed", "batch_cancelled"):
            self._on_batch_done(event)

    def set_running(self, running: bool) -> None:
        """Enable or disable the cancel button based on batch state."""
        if running:
            self._cancel_btn.configure(state="normal")
        else:
            self._cancel_btn.configure(state="disabled")

    def clear_log(self) -> None:
        """Clear the log textbox."""
        self._set_log_text("")

    def append_log(self, text: str) -> None:
        """Append a timestamped line to the log."""
        ts = datetime.datetime.now().strftime("%H:%M:%S")
        self._set_log_text(f"[{ts}] {text}\n", append=True)

    # ------------------------------------------------------------------
    # Event handlers
    # ------------------------------------------------------------------

    def _on_file_started(self, event: ProgressEvent) -> None:
        self._total_files = event.total
        self._counter_label.configure(text=f"{event.index} / {event.total}")
        self._filename_label.configure(text=event.path or "")
        # PF-1: advance bar to (index - 1) / total
        if event.total > 0:
            self._progress_bar.set((event.index - 1) / event.total)
        self.append_log(f"Converting: {event.path or 'unknown'}")

    def _on_file_completed(self, event: ProgressEvent) -> None:
        if event.total > 0:
            self._progress_bar.set(event.index / event.total)
        self._counter_label.configure(text=f"{event.index} / {event.total}")
        self.append_log(f"  ✓ Completed: {event.path or 'unknown'}")

    def _on_file_failed(self, event: ProgressEvent) -> None:
        self.append_log(f"  ✗ Failed: {event.path or 'unknown'} — {event.message or 'unknown error'}")

    def _on_batch_done(self, event: ProgressEvent) -> None:
        """PF-4: reset on completion or cancel."""
        if event.kind == "batch_completed":
            self._progress_bar.set(1.0)
            self._counter_label.configure(text=f"{event.total} / {event.total}")
            self.append_log("Batch completed.")
        else:
            self.append_log(f"Batch cancelled: {event.message or ''}")

        self._filename_label.configure(text="")
        self.set_running(False)

    def _on_cancel_clicked(self) -> None:
        """Disable the cancel button and notify parent."""
        self._cancel_btn.configure(state="disabled")
        self.append_log("Cancelling... (already-converted files are kept)")
        if self._on_cancel:
            self._on_cancel()

    # ------------------------------------------------------------------
    # Internals
    # ------------------------------------------------------------------

    def _set_log_text(self, text: str, append: bool = False) -> None:
        """Write text to the log widget (re-enable, write, re-disable)."""
        self._log.configure(state="normal")
        if not append:
            self._log.delete("1.0", "end")
        self._log.insert("end", text)
        self._log.see("end")
        self._log.configure(state="disabled")
