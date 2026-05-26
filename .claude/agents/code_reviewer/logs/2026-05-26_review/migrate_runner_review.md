# Code Review: `migrate_runner.py`

Reviewed: 2026-05-26
Target: [migrate_runner.py](.claude/skills/migrate/scripts/migrate_runner.py)
Contract: [SKILL.md](.claude/skills/migrate/SKILL.md), [validation_rules.md](.claude/skills/migrate/references/validation_rules.md)

---

## 1. Bugs / Correctness (High Priority)

### 1a. Validation rules are NOT enforced (contract violation)
`validation_rules.md` defines a binding post-migration contract: exactly 6 named files, non-zero size, >= 1 data row, expected columns per file, and a timestamp-format check on the folder. None of this is implemented. The script silently copies whatever CSVs happen to exist and reports success even if `fact_sales.csv` is missing or empty. A `validateMigration()` step must run after copy and print the required `=== Validation Report ===` summary. See [migrate_runner.py:70](.claude/skills/migrate/scripts/migrate_runner.py#L70).

### 1b. "Latest folder" logic is wrong
[migrate_runner.py:31](.claude/skills/migrate/scripts/migrate_runner.py#L31) uses `sorted(..., reverse=True)[0]` — this is a *lexicographic* sort over a glob pattern that also matches files. Two issues:
- It will pick up stray files (e.g. `.gitkeep`, `notes.txt`) as if they were folders.
- It assumes timestamp folder names sort correctly; safer is `max(..., key=os.path.getmtime)` plus an `os.path.isdir` filter.

### 1c. No-CSV case still creates an empty output folder
[migrate_runner.py:53-59](.claude/skills/migrate/scripts/migrate_runner.py#L53) creates the destination *before* checking that source CSVs exist, leaving litter on disk. Move `createOutputFolder()` after the `csv_files` check.

### 1d. Broad `except Exception`
[migrate_runner.py:67](.claude/skills/migrate/scripts/migrate_runner.py#L67) violates CLAUDE.md "catch only what you can handle." Narrow to `OSError`/`shutil.Error`.

## 2. Security

- **Path traversal / CWD coupling:** all paths are relative ([L14-16](.claude/skills/migrate/scripts/migrate_runner.py#L14)). Running from a different cwd silently writes elsewhere. Anchor to `pathlib.Path(__file__).resolve().parents[...]` and validate that resolved source/dest paths stay within the project root.
- **Untrusted CSV filenames:** `os.path.basename(csv_path)` is used as the destination name ([L62-63](.claude/skills/migrate/scripts/migrate_runner.py#L62)) — fine on its own, but combined with the unfiltered glob, any file an attacker drops in fetchapi/data gets copied. Whitelist against the 6 expected filenames from `validation_rules.md`.
- `shutil.copy2` preserves metadata from untrusted source — acceptable here, but worth noting.

## 3. Standards Deviations (CLAUDE.md)

- Module-level side effects: `os.makedirs` and `logging.basicConfig` run on import ([L19-25](.claude/skills/migrate/scripts/migrate_runner.py#L19)). Move into a `setupLogging()` function.
- Variable naming is `snake_case` (`source_folder`, `csv_path`); CLAUDE.md mandates camelCase for *functions* — variables are fine, but be consistent with PEP 8 (this is OK).
- Constants OK, but they should be `Final[str]` or wrapped in a frozen dataclass / `tuple` for immutability per CLAUDE.md.
- Docstrings are present but terse; PEP 257 expects a summary line plus `Returns:`/`Raises:` for `getLatestFetchFolder` which raises.
- f-strings in `log.info(f"...")` ([L34, L43, L66](.claude/skills/migrate/scripts/migrate_runner.py#L34)) eagerly format; prefer `log.info("Source folder: %s", folders[0])`.

## 4. Concrete Improvements

1. Add `validateMigration(outputFolder: Path) -> bool` implementing all 5 checks from [validation_rules.md](.claude/skills/migrate/references/validation_rules.md) and emit the required report.
2. Replace [L31](.claude/skills/migrate/scripts/migrate_runner.py#L31) with `max((p for p in Path(FETCH_DATA_DIR).iterdir() if p.is_dir()), key=lambda p: p.stat().st_mtime)`.
3. Migrate to `pathlib.Path` throughout; anchor to project root.
4. Whitelist filenames against the 6 expected CSVs before copy.
5. Defer output-folder creation until at least one valid CSV is found.
6. Narrow exception handling at [L67](.claude/skills/migrate/scripts/migrate_runner.py#L67) to `(OSError, shutil.Error)`.
7. Add a non-zero exit code on validation failure so callers can detect it.
