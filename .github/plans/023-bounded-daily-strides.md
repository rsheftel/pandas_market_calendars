# Bound daily stride dates on the effective calendar

1. [x] Reproduce the overflow near pandas' timestamp limit and the seven-day calendar undercount from #529.
2. [x] Count valid calendar offsets before constructing timestamps, preserving the requested stride.
3. [x] Merge current dev while retaining its independent weekly-boundary regression.
4. [x] Run the regression tests, full calendar suite, Ruff and type checks; record any baseline limitations.

Validation on 2026-12-08: the three new cases fail on current dev and pass with the fix; the full suite has 1656 passed and 1 skipped. Ruff check and format pass. Full `ty check` reports the same 61 diagnostics on dev and the fix (including test typing and existing pandas annotations); it is not a clean type-check run.
