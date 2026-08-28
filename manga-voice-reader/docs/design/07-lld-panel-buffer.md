# L3 LLD — Sliding-Window Panel Buffer (`app/playback/panel_buffer.py`)

Parent: [04-playback §1](04-playback.md). Owns constants:
`DEFAULT_AHEAD = 10`, `DEFAULT_BEHIND = 10`. Imports: stdlib only.

## 1. Class

```python
PanelLoader = Callable[[int], T]   # global index -> loaded payload

class PanelWindowBuffer(Generic[T]):
    def __init__(self, total_panels: int, loader: PanelLoader,
                 ahead: int = DEFAULT_AHEAD, behind: int = DEFAULT_BEHIND):
        # total_panels >= 1, ahead >= 1, behind >= 0, else ValueError
        # cursor starts at 0; window filled immediately (loader called eagerly
        # for every index in the initial window)
```

The payload type `T` is generic: the manifest-driven player loads `Panel`
records; an image-serving cache can load decoded bytes. The loader is only
ever invoked for indices **inside the window** — that is the memory bound.

## 2. State and invariants

- `_cursor: int`, `_loaded: dict[int, T]`.
- **Window** = `range(max(0, cursor − behind), min(total − 1, cursor + ahead) + 1)`.
- Invariants after every public call (asserted by tests, not at runtime):
  1. `set(_loaded.keys()) == set(window)` — exactly the window is resident;
  2. `0 <= cursor < total_panels`;
  3. `len(_loaded) <= behind + 1 + ahead` (≤21 by default).

## 3. API

| Member | Behavior |
|---|---|
| `cursor -> int` | current global index |
| `total_panels -> int` | document length |
| `loaded_indices -> list[int]` | sorted resident indices (introspection/tests) |
| `at_start / at_end -> bool` | `cursor == 0` / `cursor == total − 1` |
| `current() -> T` | payload at cursor (always resident) |
| `peek(offset=1) -> T \| None` | payload at `cursor+offset`; `None` if outside document **or** outside window — never triggers a load |
| `advance() -> T` | `IndexError` at end; else `cursor += 1`, refill window, return `current()` |
| `retreat() -> T` | mirror of `advance()` (M4 exposes it; implemented from day one) |
| `seek(index) -> T` | `IndexError` unless `0 <= index < total`; rebuild window around index |

## 4. `_fill_window()` (the only state-mutating helper)

```
window = compute window range
evict: del _loaded[i] for resident i not in window
load:  _loaded[i] = loader(i) for i in window not resident   # ascending order
```

Called from `__init__`, `advance`, `retreat`, `seek`. Eviction before
loading keeps peak residency at window size (+0). A far `seek` naturally
evicts everything and loads the new window — no special case.

Loader exceptions propagate to the caller of `advance`/`seek`; the buffer
does not retry or partially fill (state may hold fewer than window-size
entries after a raise; next successful call refills).

## 5. Edge cases

| Case | Behavior |
|---|---|
| Document shorter than window (e.g. 5 panels, window 21) | whole document resident; advance/retreat still bounded by `at_end`/`at_start` |
| `advance()` at last panel | `IndexError("Already at the last panel")` — caller (player/API) checks `at_end` first |
| `behind = 0` | pure forward window; retreat still works, panels re-load via the loader |
| `total_panels = 1` | `at_start and at_end` both true; only `current()` useful |

## 6. Unit tests (`tests/test_panel_buffer.py`)

Use a recording loader (`calls: list[int]`; returns the index) over
e.g. 100 panels, `ahead=10, behind=10`:
- After init: loaded = 0..10; loader called exactly 11×.
- After one `advance()`: loaded = 0..11; exactly one new load (11).
- After 30 advances: loaded = 20..40; nothing outside window resident.
- Full forward walk 0→99 visits every index exactly once in order and
  loader never receives an index outside any step's window.
- `retreat()` after advances returns the correct panel; at 0 raises.
- `seek(50)`: loaded = 40..60; previous residents evicted.
- `peek(1)`/`peek(-1)` inside window return payloads without new loads;
  `peek(15)` (outside window) returns `None` and does not call the loader.
- Constructor rejects `total_panels=0`, `ahead=0`, `behind=-1`.
