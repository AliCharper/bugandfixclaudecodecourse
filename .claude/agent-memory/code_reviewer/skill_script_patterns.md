---
name: skill-script-patterns
description: Common bugs and missing patterns found in skill runner scripts (migrate_runner.py)
metadata:
  type: project
---

## Skill Script Patterns & Pitfalls

### Module-level side effects (logging, folder creation)
**Issue:** Setup code at module level (lines 19–26 in migrate_runner.py) makes scripts hard to test and causes unexpected effects on import.

**Pattern to watch for:**
```python
# BAD: runs at import time
os.makedirs(LOG_DIR, exist_ok=True)
logging.basicConfig(...)
```

**Fix:** Move all setup to a `setup*()` or `main()` function called only from `if __name__ == "__main__"`.

---

### Validation contracts vs. implementation mismatches
**Issue:** migrate_runner.py copies CSVs with no validation, but validation_rules.md defines 6 required files, non-zero bytes, ≥1 row, expected columns, and timestamp format.

**Watch for:** When a script has a companion `.md` file (SKILL.md, validation_rules.md), read it first. If it specifies contracts (expected outputs, validation checks), **the script must enforce them**.

**Example gap:** This script should implement `validateMigration()` and emit the required `=== Validation Report ===` summary before reporting success.

---

### "Latest folder" logic fragility
**Issue:** Line 31 uses `sorted(glob.glob(...), reverse=True)[0]` — this:
1. Includes non-directories (stray files like `.gitkeep`)
2. Assumes lexicographic sort matches modification time (fails for unsorted timestamps)

**Correct pattern:**
```python
from pathlib import Path
latest = max(
    (p for p in Path(FETCH_DATA_DIR).iterdir() if p.is_dir()),
    key=lambda p: p.stat().st_mtime
)
```

---

### Relative paths + cwd coupling
**Issue:** Scripts using relative paths like `.claude/skills/fetchapi/data` will read from wrong location if cwd changes.

**Fix:** Anchor to script location:
```python
from pathlib import Path
SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = SCRIPT_DIR.parents[2]
FETCH_DATA_DIR = PROJECT_ROOT / ".claude/skills/fetchapi/data"
```

---

### Empty output folder litter
**Issue:** migrate_runner.py creates output folder *before* checking if source CSVs exist, leaving empty timestamped folders on disk.

**Pattern:** Defer resource creation (folders, files) until you know you'll actually use them.

---

### Partial copy failure masking
**Issue:** When copying multiple files in a loop, catch broad exceptions and continue silently. If file B fails, output has A and C but not B, yet script reports success.

**Fix:** Track failed files and fail the whole operation if any file copy fails.

---

### Overly broad exception handling
**Issue:** `except Exception as e:` masks bugs, prevents proper signal handling, and catches unintended exceptions.

**CLAUDE.md rule:** "Catch only what you can handle."

**In migrate_runner.py:** Use `except (OSError, shutil.Error)` instead of `Exception`.

---

## Checklist for Skill Script Reviews

- [ ] Read companion .md files (SKILL.md, validation_rules.md, etc.) first — understand the contract
- [ ] Check if module-level side effects exist (logging setup, folder creation) — should be in setup function
- [ ] Validate that all specified outputs/validations are implemented
- [ ] Check "latest folder" logic — prefer `max(..., key=mtime)` with `is_dir()` filter over `sorted(glob())`
- [ ] Check for relative path dependencies — anchor to `__file__` if present
- [ ] Look for order-of-operations issues (create output folder before input validation, etc.)
- [ ] Check exception handling is specific, not `Exception` or `BaseException`
- [ ] Look for partial failure scenarios (e.g., loop over files, some fail, script reports success)
- [ ] Verify docstrings include `Raises:` and `Returns:` per PEP 257
