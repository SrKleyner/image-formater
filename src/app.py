"""Root application window — CTkTabview, AppState, queue drain loop, BatchRunner wiring.

GS-1: resizable window with mode tabs (Single / Batch).
GS-2: system theme detection on first launch.
GS-4: responsive UI via ``root.after(100, _drain)``.
"""

from __future__ import annotations

import os
import queue
import threading
from pathlib import Path

import customtkinter as ctk

from src.batch.runner import BatchRunner, ProgressEvent
from src.core.converter import probe_avif
from src.core.formats import FormatRegistry
from src.core.options import ConversionOptions
from src.gui.input_frame import InputFrame
from src.gui.options_frame import OptionsFrame
from src.gui.progress_frame import ProgressFrame
from src.utils.app_state import AppState, load_app_state, save_app_state

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

DRAIN_INTERVAL_MS = 100  # GS-4: queue poll rate

APP_TITLE = "Imagen Converter"
WINDOW_WIDTH = 820
WINDOW_HEIGHT = 700


# ---------------------------------------------------------------------------
# Main application class
# ---------------------------------------------------------------------------


class ImagenConverterApp:
    """Root application controller.

    Owns the CTk root window, tabs, frames, and BatchRunner lifecycle.
    """

    def __init__(self) -> None:
        # --- Appearance ---
        ctk.set_appearance_mode("system")  # GS-2: OS theme
        ctk.set_default_color_theme("blue")

        # --- Window ---
        self._root = ctk.CTk()
        self._root.title(APP_TITLE)
        self._root.geometry(f"{WINDOW_WIDTH}x{WINDOW_HEIGHT}")
        self._root.minsize(600, 500)
        self._root.grid_columnconfigure(0, weight=1)
        self._root.grid_rowconfigure(0, weight=1)

        # --- Registry ---
        avif_ok = probe_avif()  # FR-4: runtime AVIF check
        self._registry = FormatRegistry(avif_available=avif_ok)

        # --- AppState ---
        self._app_state = load_app_state()

        # Apply persisted theme immediately
        if self._app_state.theme in ("system", "dark", "light"):
            ctk.set_appearance_mode(self._app_state.theme)
            self._current_theme = self._app_state.theme
        else:
            self._current_theme = "system"

        # --- Progress queue ---
        self._progress_queue: queue.Queue[ProgressEvent] = queue.Queue()

        # --- Batch runner ---
        self._runner: BatchRunner | None = None
        self._worker_thread: threading.Thread | None = None
        
        # --- Active conversion references ---
        # Store the progress_frame and convert_btn for the CURRENT conversion
        # so drain loop uses the correct ones regardless of tab switching
        self._active_progress_frame: ProgressFrame | None = None
        self._active_convert_btn: ctk.CTkButton | None = None

        # --- Build UI ---
        self._build_ui()

        # --- Post-restore actions ---
        self._restore_state()

        # --- Start drain loop (GS-4) ---
        self._root.after(DRAIN_INTERVAL_MS, self._drain_queue)

        # --- Save on close ---
        self._root.protocol("WM_DELETE_WINDOW", self._on_close)

    # ------------------------------------------------------------------
    # UI construction
    # ------------------------------------------------------------------

    def _build_ui(self) -> None:
        """Build the tabbed layout and wire frames."""

        # -- Tab view (GS-1: resizable tabs) --
        self._tabview = ctk.CTkTabview(self._root)
        self._tabview.grid(row=0, column=0, padx=10, pady=(10, 5), sticky="nsew")
        self._root.grid_rowconfigure(0, weight=1)

        self._tabview.add("Single")
        self._tabview.add("Batch")

        # -- Theme selector (top-right) --
        self._theme_combo = ctk.CTkComboBox(
            self._root,
            values=["System", "Dark", "Light"],
            command=self._on_theme_changed,
            width=100,
        )
        self._theme_combo.grid(row=0, column=0, padx=10, pady=(10, 5), sticky="ne")
        # Set initial value
        theme_map = {"system": "System", "dark": "Dark", "light": "Light"}
        self._theme_combo.set(theme_map.get(self._current_theme, "System"))

        # -- Single tab layout --
        single_tab = self._tabview.tab("Single")
        single_tab.grid_columnconfigure(0, weight=1)
        single_tab.grid_rowconfigure(0, weight=0)  # input
        single_tab.grid_rowconfigure(1, weight=0)  # options
        single_tab.grid_rowconfigure(2, weight=1)  # progress

        self._single_input = InputFrame(single_tab, on_files_changed=self._on_single_files_changed)
        self._single_input.grid(row=0, column=0, padx=5, pady=5, sticky="nsew")

        self._single_options = OptionsFrame(
            single_tab,
            registry=self._registry,
            on_options_changed=self._on_options_changed,
        )
        self._single_options.grid(row=0, column=1, padx=5, pady=5, sticky="nsew")

        self._single_progress = ProgressFrame(single_tab, on_cancel=self._on_cancel)
        self._single_progress.grid(row=1, column=0, columnspan=2, padx=5, pady=5, sticky="ew")

        # Convert button (single tab)
        self._single_convert_btn = ctk.CTkButton(
            single_tab,
            text="Convert",
            command=lambda: self._start_conversion(is_batch=False),
            height=36,
        )
        self._single_convert_btn.grid(row=2, column=0, columnspan=2, padx=5, pady=5, sticky="ew")

        # -- Batch tab layout --
        batch_tab = self._tabview.tab("Batch")
        batch_tab.grid_columnconfigure(0, weight=1)
        batch_tab.grid_rowconfigure(0, weight=0)  # input
        batch_tab.grid_rowconfigure(1, weight=0)  # options
        batch_tab.grid_rowconfigure(2, weight=1)  # progress

        self._batch_input = InputFrame(batch_tab, on_files_changed=self._on_batch_files_changed)
        self._batch_input.grid(row=0, column=0, padx=5, pady=5, sticky="nsew")

        self._batch_options = OptionsFrame(
            batch_tab,
            registry=self._registry,
            on_options_changed=self._on_options_changed,
        )
        self._batch_options.grid(row=0, column=1, padx=5, pady=5, sticky="nsew")

        self._batch_progress = ProgressFrame(batch_tab, on_cancel=self._on_cancel)
        self._batch_progress.grid(row=1, column=0, columnspan=2, padx=5, pady=5, sticky="ew")

        # Convert button (batch tab)
        self._batch_convert_btn = ctk.CTkButton(
            batch_tab,
            text="Convert Batch",
            command=lambda: self._start_conversion(is_batch=True),
            height=36,
        )
        self._batch_convert_btn.grid(row=2, column=0, columnspan=2, padx=5, pady=5, sticky="ew")

    def _restore_state(self) -> None:
        """Restore persisted preferences into the UI."""
        state = self._app_state

        # Restore options in both tabs
        for opts_frame in (self._single_options, self._batch_options):
            opts_frame.populate_from_state(
                last_format=state.last_format,
                last_quality=state.last_quality,
                last_output_dir=state.last_output_dir,
                batch_mode=state.batch_mode,
            )

    # ------------------------------------------------------------------
    # Conversion orchestration
    # ------------------------------------------------------------------

    def _start_conversion(self, is_batch: bool = False) -> None:
        """Build ConversionOptions, create a BatchRunner, and start the worker thread."""
        # Pick the active tab's frames
        if is_batch:
            input_frame = self._batch_input
            options_frame = self._batch_options
            progress_frame = self._batch_progress
            convert_btn = self._batch_convert_btn
        else:
            input_frame = self._single_input
            options_frame = self._single_options
            progress_frame = self._single_progress
            convert_btn = self._single_convert_btn

        files = input_frame.files
        if not files:
            progress_frame.append_log("No files selected.")
            return

        output_dir = options_frame.output_dir
        if not output_dir:
            progress_frame.append_log("Please select an output directory.")
            return

        # Compute common_root for mirror mode
        common_root: str | None = None
        if options_frame.batch_mode == "mirror":
            common_root = os.path.commonpath(files)

        # Build options
        opts = ConversionOptions(
            target_format=options_frame.selected_format_id,
            quality=options_frame.quality,
            output_dir=output_dir,
            output_mode=options_frame.batch_mode,
            common_root=common_root,
        )

        # Persist last-used options
        self._app_state.last_format = opts.target_format
        self._app_state.last_quality = opts.quality
        self._app_state.last_output_dir = opts.output_dir
        self._app_state.batch_mode = opts.output_mode

        # Clear progress from last run
        progress_frame.clear_log()
        progress_frame.append_log(f"Starting conversion: {len(files)} file(s) → {opts.target_format}")
        progress_frame.set_running(True)

        # Disable convert button while running
        convert_btn.configure(state="disabled")
        
        # Store references for drain loop (fixes tab-switching bug)
        self._active_progress_frame = progress_frame
        self._active_convert_btn = convert_btn

        # Create runner and start worker thread
        self._runner = BatchRunner(files, opts)
        self._worker_thread = threading.Thread(
            target=self._runner.start,
            args=(self._progress_queue,),
            daemon=True,
        )
        self._worker_thread.start()

    def _on_cancel(self) -> None:
        """Cancel button handler — sets the cancel event on the runner."""
        if self._runner:
            self._runner.cancel()

    # ------------------------------------------------------------------
    # Queue drain loop (GS-4)
    # ------------------------------------------------------------------

    def _drain_queue(self) -> None:
        """Process all pending ProgressEvents and update the UI.

        Re-schedules itself every DRAIN_INTERVAL_MS while the runner
        is active or events are in the queue.
        """
        # Use the stored references from when conversion started
        # This fixes the tab-switching bug where events were lost
        if self._active_progress_frame is None or self._active_convert_btn is None:
            # No active conversion, just re-schedule to keep checking
            self._root.after(DRAIN_INTERVAL_MS, self._drain_queue)
            return
        
        progress_frame = self._active_progress_frame
        convert_btn = self._active_convert_btn

        # Drain all available events
        had_events = False
        while True:
            try:
                event = self._progress_queue.get_nowait()
                had_events = True
                progress_frame.process_event(event)

                # Re-enable convert button on terminal events
                if event.kind in ("batch_completed", "batch_cancelled"):
                    self._root.after(0, lambda b=convert_btn: b.configure(state="normal"))
                    # Clear active references since conversion is done
                    self._active_progress_frame = None
                    self._active_convert_btn = None

            except queue.Empty:
                break

        # Re-schedule
        runner_active = self._runner is not None and self._runner.is_running()
        if runner_active or had_events:
            self._root.after(DRAIN_INTERVAL_MS, self._drain_queue)

    # ------------------------------------------------------------------
    # Persistence & lifecycle
    # ------------------------------------------------------------------

    def _persist_state(self) -> None:
        """Save current UI state to AppState and persist to disk."""
        # Pick a representative options frame (batch is fine)
        opts = self._batch_options

        self._app_state.theme = self._current_theme
        self._app_state.last_format = opts.selected_format_id
        self._app_state.last_quality = opts.quality
        self._app_state.last_output_dir = opts.output_dir
        self._app_state.batch_mode = opts.batch_mode

        save_app_state(self._app_state)

    def _on_close(self) -> None:
        """Save state and destroy the window."""
        self._persist_state()
        self._root.destroy()

    # ------------------------------------------------------------------
    # Theme handling (GS-2)
    # ------------------------------------------------------------------

    def _on_theme_changed(self, choice: str) -> None:
        """Handle theme combo selection."""
        theme_map = {"System": "system", "Dark": "dark", "Light": "light"}
        new_theme = theme_map.get(choice, "system")
        ctk.set_appearance_mode(new_theme)
        self._current_theme = new_theme
        self._app_state.theme = new_theme

    # ------------------------------------------------------------------
    # Callbacks from frames
    # ------------------------------------------------------------------

    def _on_single_files_changed(self, files: list[str]) -> None:
        """Called when single-tab file list changes."""
        pass  # can be used for validation hints later

    def _on_batch_files_changed(self, files: list[str]) -> None:
        """Called when batch-tab file list changes."""
        pass

    def _on_options_changed(self) -> None:
        """Called when any option changes — persist state."""
        self._persist_state()

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def run(self) -> None:
        """Start the main event loop."""
        self._root.mainloop()


# ---------------------------------------------------------------------------
# Module-level entry point
# ---------------------------------------------------------------------------


def run() -> None:
    """Create and run the Imagen Converter application."""
    app = ImagenConverterApp()
    app.run()


# ---------------------------------------------------------------------------
# Standalone entry point
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    run()
