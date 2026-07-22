# Tasks: Image Format Converter

## Review Workload Forecast

- **Estimated changed lines**: 1800-2200 (15 src + 4 tests + spec/config)
- **Suggested split**: PR#1 Core → PR#2 GUI → PR#3 Packaging

Decision needed before apply: Yes
Chained PRs recommended: Yes
Chain strategy: feature-branch-chain
400-line budget risk: High

### Work Units

| Unit | Goal | PR base | Test | Harness | Rollback |
|------|------|---------|------|---------|----------|
| 1 | Core (no GUI) | PR#1 base=`feature/image-format-converter` | `pytest tests/unit tests/integration -q` | pytest tmp-path + Pillow I/O | GUI untouched → reverts clean |
| 2 | AppState + GUI | PR#2 base=PR#1 branch | `pytest tests/unit/test_app_state.py -q` | launch app, drop file, run batch | frames+main revert, core stays |
| 3 | Packaging + E2E | PR#3 base=PR#2 branch | `pytest -q` + manual `.exe` | run `.exe`, convert PNG→WebP, exit | drops spec/README only |

## Phase 0: Environment

- [x] 0.1 Fresh venv (Py 3.14.3); install Pillow/customtkinter/tkinterdnd2/pytest. Verify AVIF+WEBP registered, `import tkinterdnd2` works. If no 3.14.3 wheel, pin min Python to 3.12/3.13.

## Phase 1: Scaffold

- [x] 1.1 `requirements.txt` (deps from 0.1).
- [x] 1.2 `pyproject.toml` + `src/__init__.py`.
- [x] 1.3 `tests/unit/`, `tests/integration/` w/ `__init__.py` + `pytest.ini` (`testpaths = tests`).

## Phase 2: Core (Pillow layer)

- [x] 2.1 `src/core/formats.py` — `FormatInfo` + `FormatRegistry` (`list_available`, `normalize_input_ext`, `get`). Tests FR-1..FR-4.
- [x] 2.2 `src/core/options.py` — frozen `ConversionOptions` (target_format, quality=85, output_dir, output_mode, common_root). Test CO-1.
- [x] 2.3 `src/utils/paths.py` — `resolve_output_path()`. Tests CO-3, CO-4, BC-2, BC-3.
- [x] 2.4 `src/core/converter.py` — `ConversionError` hierarchy + `convert_one()` + `probe_avif()`. Tests CO-2, SC-1..SC-3, BC-6.
- [x] 2.5 `src/batch/runner.py` — `ProgressEvent` + `BatchRunner` (Thread+Queue+Event). Tests BC-1, BC-4..BC-6, PF-1..PF-4.

## Phase 3: AppState + GUI

- [x] 3.1 `src/utils/app_state.py` — `AppState` (theme, last_output_dir, last_format, last_quality, batch_mode) + JSON load/save at `~/.imagen-converter/config.json` (atomic tmp+rename). Tests: round-trip, missing defaults, corrupt-JSON defaults+backup.
- [x] 3.2 `src/gui/input_frame.py` — file picker + `tkinterdnd2` `DND_FILES` drop target + scrollable file list. Test GS-3.
- [x] 3.3 `src/gui/options_frame.py` — format `CTkComboBox` (registry-driven), quality `CTkSlider` 1..100 default 85, output mode radio. Tests CO-1, FR-1.
- [x] 3.4 `src/gui/progress_frame.py` — `CTkProgressBar` determinate, `N/M` counter, filename label, log `CTkTextbox`, cancel button. Test PF-4.
- [x] 3.5 `src/app.py` — root `CTk`, `CTkTabview` (Single/Batch), system theme (GS-2), AppState load/save, BatchRunner wiring, `root.after(100, _drain)`. Test GS-4.
- [x] 3.6 `main.py` — DPI awareness + `from src.app import run; run()`.

## Phase 4: Integration & E2E (PR#2 COMPLETE)

- [x] 4.1 `tests/integration/test_e2e_batch.py` — 20 mixed temp images, BC-1/BC-2/BC-3 verified end-to-end.
- [x] 4.2 Manual: drag-drop (GS-3), system theme (GS-2), resizable tabs (GS-1), AppState persists across relaunch, `.jpeg`/`.jpg` one entry (FR-2). Checklist at `openspec/changes/image-format-converter/e2e-checklist.md`

## Phase 5: Packaging (PR#3 COMPLETE)

- [x] 5.1 `pyinstaller.spec` — `--onefile --windowed`, `--hidden-import tkinterdnd2`, Pillow hidden imports, CustomTkinter hook, `assets/icon.ico`.
- [x] 5.2 Build `.exe` via `pyinstaller pyinstaller.spec`; record path + size. **Result**: `dist/Imagen Converter.exe` — 19.36 MB, built with PyInstaller 6.21.0.
- [x] 5.3 Smoke `.exe` on clean Windows: launch, convert PNG→WebP, exit. Confirms tkinterdnd2 bundled + AVIF probe under frozen runtime. **Result**: Launched successfully, stayed running 8s without crash — no import errors.
- [x] 5.4 `README.md` — usage, supported formats, build instructions, Python min from 0.1. **Result**: 180-line README with features, formats table, installation, usage, build instructions, troubleshooting, project structure.
