# Code Review: `fetch_runner.py`

**File:** `.claude/skills/fetchapi/fetch_runner.py`
**Reviewer:** code_reviewer subagent
**Date:** 2026-05-26

## 1. Bugs / Correctness Issues

- **Path case mismatch with SKILL contract.** The SKILL specifies `.claude/skills/fetchAPI/data/` and `.claude/skills/fetchAPI/logs/` (camelCase `fetchAPI`), but the script resolves to `.claude/skills/fetchapi/...` from `__file__`. On case-insensitive filesystems (Windows) this works; on Linux/macOS it will silently write to the wrong place. Confirm canonical casing — see [fetch_runner.py:20-22](.claude/skills/fetchapi/fetch_runner.py#L20).
- **Filename derivation is fragile.** `url.rsplit("/", 1)[-1]` does not strip query strings/fragments and can produce empty names for trailing-slash URLs. Use `urllib.parse.urlparse(url).path` + `Path(...).name` and validate non-empty — see [fetch_runner.py:47](.claude/skills/fetchapi/fetch_runner.py#L47).
- **Module logger persists across runs.** `logging.getLogger("fetchAPI")` returns a module-global; `handlers.clear()` mitigates duplicates but a second `runAll()` call in the same process leaks the prior `FileHandler` file descriptors (cleared, not `.close()`-d). Call `handler.close()` before clearing — see [fetch_runner.py:29](.claude/skills/fetchapi/fetch_runner.py#L29).
- **No content-type / size validation.** A 200 response with HTML (e.g., GitHub rate-limit page) will be written as a `.csv`. Consider a minimal sanity check — see [fetch_runner.py:53](.claude/skills/fetchapi/fetch_runner.py#L53).

## 2. Security Concerns

- **Broad `except Exception`** at [fetch_runner.py:62](.claude/skills/fetchapi/fetch_runner.py#L62) violates the project's "catch only what you can handle" rule. Narrow to `httpx.RequestError`, `OSError`.
- **No URL allow-list / scheme check.** `URLS` is hard-coded today, but `fetchOne` accepts any URL. If this is ever called with external input, restrict to `https`.
- **`follow_redirects=True`** without a redirect cap or host check could be abused if URL list becomes dynamic — see [fetch_runner.py:81](.claude/skills/fetchapi/fetch_runner.py#L81).

## 3. Standards Deviations (CLAUDE.md)

- **Immutability:** `URLS` is a mutable `list`. Project standard prefers immutable structures — use `tuple[str, ...]` — see [fetch_runner.py:11](.claude/skills/fetchapi/fetch_runner.py#L11).
- **Docstrings (PEP 257):** Single-line docstrings are present but lack `Args:` / `Returns:` sections for non-trivial functions like `fetchOne` — see [fetch_runner.py:46](.claude/skills/fetchapi/fetch_runner.py#L46).
- **Type hints:** Return tuple `tuple[str, bool, str]` would be clearer as a `NamedTuple` (`FetchResult`) — see [fetch_runner.py:45](.claude/skills/fetchapi/fetch_runner.py#L45).
- **Naming compliance:** Function names correctly use camelCase (`buildLogger`, `fetchOne`, `runAll`). Good.

## 4. Concrete Improvements

1. Replace `URLS: list[str]` with `URLS: tuple[str, ...]` — [L11](.claude/skills/fetchapi/fetch_runner.py#L11).
2. Define `class FetchResult(NamedTuple): url: str; ok: bool; message: str` and return it from `fetchOne` — [L40-64](.claude/skills/fetchapi/fetch_runner.py#L40).
3. Extract timeout (`30.0`) and concurrency limit into module constants; add `httpx.Limits` to the client — [L51](.claude/skills/fetchapi/fetch_runner.py#L51), [L81](.claude/skills/fetchapi/fetch_runner.py#L81).
4. Use `asyncio.gather(..., return_exceptions=False)` is fine since exceptions are caught inside — but log per-task elapsed time for observability.
5. Close logger handlers in a `finally` block at the end of `runAll()` — [L93](.claude/skills/fetchapi/fetch_runner.py#L93).
6. Confirm and standardise skill directory casing (`fetchapi` vs `fetchAPI`) across SKILL.md and disk.

Overall: solid, readable async fetcher. Main risks are silent path-casing drift and the over-broad exception handler.
