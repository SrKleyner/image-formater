# Manual E2E Checklist — Image Format Converter

**Task 4.2** — Manual end-to-end verification steps for PR#2 (AppState + GUI).

## Prerequisites

- Python 3.12+ with venv active
- All deps installed (`pip install -r requirements.txt`)
- Run from project root: `python main.py`

---

## 1. Window & Tabs (GS-1)

| Step | Action | Expected |
|------|--------|----------|
| 1.1 | Launch `python main.py` | Window opens (820×700), title "Imagen Converter" |
| 1.2 | Resize window | Window resizes, tabs and frames stretch with it |
| 1.3 | Click "Batch" tab | Batch tab content visible (InputFrame, OptionsFrame, ProgressFrame) |
| 1.4 | Click "Single" tab | Single tab content visible |

✅ **PASS / FAIL** — Notes:

---

## 2. System Theme (GS-2)

| Step | Action | Expected |
|------|--------|----------|
| 2.1 | First launch (no config) | Theme matches OS setting (dark/light) |
| 2.2 | Change theme dropdown to "Dark" | UI switches to dark mode immediately |
| 2.3 | Change theme dropdown to "Light" | UI switches to light mode immediately |
| 2.4 | Close and reopen app | Theme persists from last session (saved in AppState) |

✅ **PASS / FAIL** — Notes:

---

## 3. Drag-and-Drop (GS-3)

| Step | Action | Expected |
|------|--------|----------|
| 3.1 | Drag 3 PNG files from Explorer onto the "Drag & drop image files here" zone | File paths appear in the scrollable file list |
| 3.2 | Drag a non-image file (e.g. `.txt`) | File is filtered out (not added) |
| 3.3 | Drag a mix of image + non-image | Only image files appear in the list |
| 3.4 | Click the × button next to a file | File is removed from the list |

✅ **PASS / FAIL** — Notes:

---

## 4. File Picker Button

| Step | Action | Expected |
|------|--------|----------|
| 4.1 | Click "Add Files..." | File dialog opens, filtered to image types |
| 4.2 | Select multiple image files | All appear in the list |
| 4.3 | Click "Clear All" | All files removed, "0 file(s)" shown |

✅ **PASS / FAIL** — Notes:

---

## 5. Format Selector (FR-1)

| Step | Action | Expected |
|------|--------|----------|
| 5.1 | Open format dropdown | Sees: JPG, WebP, PNG (and AVIF if supported) |
| 5.2 | Select "WebP" | Dropdown shows "WebP" |
| 5.3 | Select "PNG" | Quality slider disables (shows "N/A (lossless)") |
| 5.4 | Select "JPG" | Quality slider re-enables |

✅ **PASS / FAIL** — Notes:

---

## 6. Quality Slider (CO-1, CO-2)

| Step | Action | Expected |
|------|--------|----------|
| 6.1 | Default value | Slider starts at 85 |
| 6.2 | Drag slider to 50 | Label shows "Quality: 50" |
| 6.3 | Drag slider to 100 | Label shows "Quality: 100" |
| 6.4 | Switch format to PNG | Slider disables, label shows "N/A (lossless)" |

✅ **PASS / FAIL** — Notes:

---

## 7. Output Directory

| Step | Action | Expected |
|------|--------|----------|
| 7.1 | Click "Browse..." | Directory picker dialog opens |
| 7.2 | Select a folder | Path appears in the entry field |
| 7.3 | Type a path manually | Path is accepted |

✅ **PASS / FAIL** — Notes:

---

## 8. Batch Mode

| Step | Action | Expected |
|------|--------|----------|
| 8.1 | "Single folder (flat)" is selected by default | Radio button is checked |
| 8.2 | Select "Preserve folder structure (mirror)" | Radio switches |
| 8.3 | Switch back to "Single folder" | Radio switches back |

✅ **PASS / FAIL** — Notes:

---

## 9. Single File Conversion

| Step | Action | Expected |
|------|--------|----------|
| 9.1 | In Single tab, add 1 PNG file | File appears in list |
| 9.2 | Set format to WebP, quality 80 | Options set |
| 9.3 | Set output directory via Browse... | Directory selected |
| 9.4 | Click "Convert" | Progress shows: file started → completed → "Batch completed." |
| 9.5 | Check output dir | `{name}.webp` exists and is valid |

✅ **PASS / FAIL** — Notes:

---

## 10. Batch Conversion (BC-1)

| Step | Action | Expected |
|------|--------|----------|
| 10.1 | In Batch tab, add 5+ PNG files | All appear in list |
| 10.2 | Set format to JPG, quality 85 | Options set |
| 10.3 | Set output directory | Directory selected |
| 10.4 | Click "Convert Batch" | Progress bar advances, counter shows N/5, log shows each file |
| 10.5 | Wait for completion | "Batch completed." logged, bar at 100% |
| 10.6 | Check output dir | All 5 JPGs exist and are valid |

✅ **PASS / FAIL** — Notes:

---

## 11. Cancel (BC-4)

| Step | Action | Expected |
|------|--------|----------|
| 11.1 | Add 20+ files in Batch tab | List populated |
| 11.2 | Start conversion | Converting begins |
| 11.3 | Click "Cancel" while running | "Cancelling..." logged, button disables, pending files stop |
| 11.4 | Check output dir | Already-converted files remain; not all 20 are present |

✅ **PASS / FAIL** — Notes:

---

## 12. AppState Persistence (3.1)

| Step | Action | Expected |
|------|--------|----------|
| 12.1 | Set theme to Dark, format to WebP, quality to 75, output dir to some folder | Options changed |
| 12.2 | Close the app | Window closes |
| 12.3 | Reopen the app | Theme is Dark, format is WebP, quality is 75, output dir is restored |
| 12.4 | Check `~/.imagen-converter/config.json` | File exists, contains valid JSON with saved values |

✅ **PASS / FAIL** — Notes:

---

## 13. Corrupt Config Recovery

| Step | Action | Expected |
|------|--------|----------|
| 13.1 | Edit `~/.imagen-converter/config.json` to contain invalid JSON (`{{{broken`) | File corrupted |
| 13.2 | Launch the app | App launches with default settings (no crash) |
| 13.3 | Check `~/.imagen-converter/` | `config.json.corrupt` exists with the broken content; new `config.json` created on next save |

✅ **PASS / FAIL** — Notes:

---

## 14. Responsive UI (GS-4)

| Step | Action | Expected |
|------|--------|----------|
| 14.1 | Start a 20-file batch | Conversion running |
| 14.2 | Switch tabs (Single ↔ Batch) | Tab switching is instant, no freeze |
| 14.3 | Switch theme during conversion | Theme changes immediately |
| 14.4 | Window remains movable and resizable | No "Not Responding" title bar |

✅ **PASS / FAIL** — Notes:

---

## Summary

- **Total checks**: _____ / _____ passed
- **Issues found**: 
- **Tester**: 
- **Date**: 
