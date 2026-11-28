# HSR Currency War · Phantasmoon Wishpower Calculator

[中文](README.md) ｜ English

A small PyQt6 tool for planning event progress: it records the wishpower gained from each cleared stage and tells you whether the remaining stages can still reach the 900 target.

## Features

- **Chinese / English switch**: the `EN` / `中` button in the top-right corner re-renders every label, verdict and tip immediately; the choice is remembered across restarts in `settings.ini` next to the app (the project root when running from source), so nothing is written to the registry and the folder stays portable
- **Title bar**: custom caption with pin (always on top, highlighted while active), minimise, maximise/restore and close; drag it to move the window, double-click to maximise
- **Status row**: current stage, bond count, next wishpower goal and Feiying (绯英) bonus level, plus `Reset` and the language switch on the right
- **Wishpower value**: shown in a large editable box; the right side always shows what a clear and a perfect clear are worth
- **Stage actions**: `Clear` / `Perfect` award wishpower and advance the stage; `Back` undoes the last entry from the history (refunds its wishpower and drops the record). Both clear buttons are disabled on the last stage; `Reset` returns everything to the initial state (wish, stage, bond count, Feiying level and history)
- **Verdict**:
  - `On track` (green) / `No chance` (red): whether the target is still reachable if every remaining stage yields the maximum (max bonds + max Feiying)
  - The latest stage by which the bond count must be maxed, computed both under "everything maxed" and "current Feiying level"
  - Whether the current Feiying level is enough, and the minimum level that would be
- **Tips panel**: the `Tips` button (bottom-left) pops a panel on the left with usage advice
- **History panel**: the `History` button (bottom-right) pops a panel on the right listing stage and wishpower gained

## Rules

Every number lives in the constants at the top of `logic.py`; change them there instead of touching the UI.

| Item | Value |
| --- | --- |
| Target wishpower | 900 |
| Sub-goals | 18 / 36 / 80 / 120 / 160 / 210 / 270 / 420 / 660 / 900 |
| Stages | 1-1 to 1-9 (skip 1-5), 2-1 to 2-7 (skip 2-3), 3-1 to 3-6 (skip 3-3) — 19 in total |
| Bond count → wishpower per clear | 1, 2: 0; 3, 4: 3; 5, 6: 10; 7, 8: 20; 9: 60 |
| Feiying bonus | Lv.1 to Lv.4 add +1 / +2 / +4 / +6 |

Scoring: `clear = bond score + Feiying bonus`, `perfect clear = bond score × 2 + Feiying bonus` (the bonus is flat and is not doubled).

## Run from source

Requires Python 3.10+ (the code uses `int | None` annotations) and PyQt6.

```bash
python -m venv .venv
.venv/Scripts/activate        # Windows; use source .venv/bin/activate on macOS / Linux
pip install -r requirements.txt
python main.py
```

## Tests

`logic.py` does not import Qt, so the tests need no display:

```bash
python -m unittest
```

They cover scoring, undo, the feasibility checks and minimum Feiying level, plus i18n key completeness and language switching.

## Build the exe from source

On Windows, from a clean clone to a shippable exe:

```bash
# 1. virtual environment and runtime dependencies
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt

# 2. make sure the app runs
python main.py

# 3. install the packaging tool and build
pip install pyinstaller
python -m PyInstaller --noconfirm --clean HsrCwPwCalculator.spec
```

The result is a single file, `dist/HsrCwPwCalculator.exe` (about 35 MB, no console window) — that one file is all you need to distribute.

Notes:

- The exe icon comes from `Icon.ico`; the window icon at runtime comes from `Icon.png`, which is bundled into the exe (`main.py` looks it up through `sys._MEIPASS`)
- A one-file build unpacks itself to a temp folder on every start, so the first window takes about a second. Switch the spec to a one-folder build (`EXE` + `COLLECT`) if you prefer instant startup
- `build/` and `dist/` are ignored by `.gitignore`
- On macOS / Linux the `icon=` option is ignored and the output has no extension

## Project layout

```
main.py                entry point: QApplication, main window, application icon
ui.py                  PyQt6 widgets — every Qt import lives here
logic.py               pure logic and data (rules, GameState, feasibility), no Qt
i18n.py                Chinese / English strings and the language switch
test_logic.py          tests for the logic
test_i18n.py           tests for the strings
Icon.png               application icon (runtime)
Icon.ico               application icon for the exe (generated from the PNG)
HsrCwPwCalculator.spec PyInstaller build configuration (one-file)
```

`logic.GameState` uses a subscriber pattern: every button press or edit notifies the callbacks registered with `subscribe()`, and the UI repaints from the state, so all displays stay in sync.

## License

[MIT](LICENSE)
