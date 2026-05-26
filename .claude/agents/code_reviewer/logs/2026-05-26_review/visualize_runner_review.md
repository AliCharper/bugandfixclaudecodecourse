# Code Review: `visualize_runner.py`

Date: 2026-05-26
Scope: [.claude/skills/visualize/scripts/visualize_runner.py](.claude/skills/visualize/scripts/visualize_runner.py)
Contract: [.claude/skills/visualize/SKILL.md](.claude/skills/visualize/SKILL.md)

---

## 1. Bugs / Correctness (highest priority)

- **"Latest folder" by lexical sort is fragile.** [visualize_runner.py:17](.claude/skills/visualize/scripts/visualize_runner.py#L17) uses `sorted(glob(...), reverse=True)`. This only works if folder names are zero-padded ISO timestamps. Any non-timestamp directory (e.g. `.gitkeep`, `tmp`, `archive`) sorts ahead of real data. Prefer `max(..., key=os.path.getmtime)` and filter to directories only via `os.path.isdir`.
- **No matplotlib cleanup.** [visualize_runner.py:35-43](.claude/skills/visualize/scripts/visualize_runner.py#L35) creates a figure and never calls `plt.close(fig)`. On repeated runs / imports this leaks figures and triggers the `RuntimeWarning: More than 20 figures have been opened`. Capture `fig = plt.figure(...)` and `plt.close(fig)` in a `finally` block.
- **Hardcoded filename and columns with no validation.** [visualize_runner.py:29](.claude/skills/visualize/scripts/visualize_runner.py#L29) assumes `fact_sales.csv` exists, and [L33](.claude/skills/visualize/scripts/visualize_runner.py#L33) assumes `store_sk` and `net_amount` columns exist. A missing file raises a raw `FileNotFoundError`; missing columns raise a cryptic `KeyError`. Validate explicitly and raise a domain-specific error message.
- **Empty / malformed CSV not handled.** [visualize_runner.py:29-33](.claude/skills/visualize/scripts/visualize_runner.py#L29) — an empty `fact_sales.csv` produces an empty groupby and a blank chart silently saved as success. Guard with `if df.empty: raise ValueError(...)`.
- **No `encoding="utf-8"` on `read_csv`.** On Windows this defaults to cp1252 and can corrupt non-ASCII store names.

## 2. Output / Artifact Concerns

- **Silent PNG overwrite.** [visualize_runner.py:42-43](.claude/skills/visualize/scripts/visualize_runner.py#L42) always writes `sales_by_store.png` with no timestamp or run id, so prior charts are lost without warning. Consider `sales_by_store_<latest_folder_name>.png` or a `--force` flag.
- **Output path not configurable.** [visualize_runner.py:13](.claude/skills/visualize/scripts/visualize_runner.py#L13) is a module constant; SKILL.md hardcodes the same path, but the script has no CLI args for input folder, output dir, or chart title. Use `argparse` for testability.
- **Relative paths break when CWD differs.** [visualize_runner.py:12-13](.claude/skills/visualize/scripts/visualize_runner.py#L12) — resolve relative to `Path(__file__).resolve().parents[3]` so it works regardless of where the script is invoked.
- Chart content matches SKILL.md promise ("bar chart of total sales per store"), good.

## 3. Standards Deviations (per `.claude/CLAUDE.md`)

- **Missing PEP 257 docstrings** on `getLatestFolder` [L16](.claude/skills/visualize/scripts/visualize_runner.py#L16) and `runVisualize` [L24](.claude/skills/visualize/scripts/visualize_runner.py#L24). Module docstring exists, good.
- **snake_case locals are fine**, but per project standard `camelCase` for functions is honored — keep it.
- **Mutable module-level constants** [L12-13](.claude/skills/visualize/scripts/visualize_runner.py#L12) — consider `Final[str]` from `typing` for immutability intent.
- **No `__all__`**, no logging (uses bare `print`). Swap to `logging` for production hygiene.

## 4. Concrete Suggestions

1. Replace [L17](.claude/skills/visualize/scripts/visualize_runner.py#L17) with a directory-only, mtime-based selector.
2. Wrap [L35-43](.claude/skills/visualize/scripts/visualize_runner.py#L35) in `try/finally` with `plt.close(fig)`.
3. Add column/file validation before [L33](.claude/skills/visualize/scripts/visualize_runner.py#L33).
4. Add `argparse` so input folder, output path, and group/value columns are CLI-driven.
5. Add docstrings + `Final` typed constants.
