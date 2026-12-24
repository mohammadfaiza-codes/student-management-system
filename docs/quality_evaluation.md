# Quality Improvement Evaluation (LO5)

This compares the Student Management System at the end of LO4 (tag
`v1.0`) with the merged LO5 version on `main`. Every figure was measured
with a tool; none is an estimate.

## Before vs after

| Dimension | Before (LO4 v1.0) | After (LO5) | How it was measured |
|---|---|---|---|
| Automated tests | 13 unittest tests | **84 pytest tests** (34 parametrised validation cases) | `pytest` |
| Code coverage (lines + branches) | 57% overall; `app.py` **0%** | **100%** overall and in every file | `coverage report` |
| Test case types | mostly normal cases | normal, boundary and invalid cases for every rule, plus an end-to-end run | test design table |
| Known defects | 8 found in the audit | **0 open**: 8 fixed, plus 2 more found and fixed in code review | regression tests |
| Crashes on bad input or Ctrl+C | 4 different tracebacks | **0**: every error is a one-line message | CLI tests, manual runs |
| PEP 8 issues | 54 | **0** | `pycodestyle` |
| Functions with docstrings | 9 of 21; none with Args/Returns | **33 of 33**, with Args, Returns and Raises | `ast` scan |
| Documentation | README and design notes | README, user guide, technical guide, API reference, review notes, this evaluation | `docs/` |
| Delivery pipeline | none: tests run only if remembered | **GitHub Actions on every push and PR**, Python 3.10–3.14, 90% coverage gate | Actions tab |
| Code review | individual development only | pull request with 6 line comments: 5 fixed, 1 deferred with reason | PR #1 |
| Security | username leak by message and timing (~250x); permanent lockout | same message and similar timing; administrators can unlock | `test_security.py` |

## Why each improvement matters

**Testing: correctness.** Before LO5 the user interface had no tests at
all, and that is exactly where three of the eight defects were. The test
suite now runs in about 7 seconds. Every test was written to fail first,
so we know each one really detects its bug.

**Documentation: understanding.** The user guide answers the question
users actually ask ("what does this error mean and what do I do?"). The
technical guide lets a new developer find their way around, and also
records what the system does *not* do yet.

**Code quality: readability.** The menu table means the text on screen
and the code that runs come from one place. The single `get_result()`
means the pass mark can be changed in one line.

**Delivery: automated confidence.** CI tested every commit on five Python
versions in under a minute. A pull request cannot quietly reduce coverage
below 90% or break PEP 8.

**Review: team insight.** The review found two real bugs in code that had
just passed 83 tests. Tests check what the developer expects; a reviewer
asks what the developer did not expect.

## Honest limits

- 100% coverage means every line and branch ran in a test, not that every
  possible input was tried.
- The code review was AI-assisted (see `peer_review.md`). A classmate
  review would add a second human perspective.
- The deferred item and the known limitations are listed in
  `technical.md`.
