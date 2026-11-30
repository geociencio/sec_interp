# Session 2026-11-29 — Analyzer 1.20 Docstring Audit

## Objective

Evaluate `qgis-plugin-analyzer 1.20.0` and its new `docs validate` command for
`Args`, `Returns`/`Yields` and `Raises`, then decide whether it can become a gate.

## Result

- Analyzer upgraded and pinned to **1.20.0**; lockfile synced.
- `docs validate` audited:
  - default: **858 errors / 40 warnings** across 207 files and 1,081 public items;
  - `--skip-short-docstrings`: **6 errors / 21 warnings**.
- The default count is dominated by summary-only docstrings, not incorrect
  existing sections.
- No gate enabled yet; report and adoption plan recorded.
- Quality score and `project_context.json` are unchanged by `docs validate`.

## Findings

Default breakdown:

| Code | Count |
| :--- | ---: |
| `DOCSTRING_UNDOCUMENTED_PARAM` | 612 |
| `DOCSTRING_MISSING_RETURN` | 246 |
| `DOCSTRING_MISSING_RAISES` | 22 |
| `DOCSTRING_MISSING` | 13 |
| `DOCSTRING_UNKNOWN_RAISE` | 5 |

Remaining errors with `--skip-short-docstrings`:

1. `PerformanceMonitor.measure_operation` — missing `Yields`.
2. `ProfileLineVectorExporter.export` — missing `Returns`.
3. `GeologyVectorExporter.export` — missing `Returns`.
4. `StructureVectorExporter.export` — missing `Returns`.
5. `AxesVectorExporter.export` — missing `Returns`.
6. `SecInterpDialog.show_dialog` — missing `Returns`.

Warnings worth reviewing:

- 5 × `DOCSTRING_UNKNOWN_RAISE` in `core/validation/validators.py`.
- `create_vector_writer` missing `Raises` (`OSError`, `ValueError`).
- `DrillholeExtractor.extract_context` missing `Raises` (`ValidationError`).
- `BasePage.get_data` missing `NotImplementedError`.
- Missing module docstrings and the nested `topo_handler`.

## Changes

- `pyproject.toml`: `qgis-plugin-analyzer>=1.20.0`.
- `uv.lock` updated.
- `docs/research/qgis_plugin_analyzer_1.20_docstring_audit.md`: full audit,
  commands, findings, false-positive notes and adoption plan.
- CHANGELOG, next_steps, task board and DEVELOPMENT_LOG updated.
- Commit `19c7c987`.

## Verification

- 857 tests OK (2 skipped).
- Ruff/format and forge lint clean.
- `forge metrics validate` consistent.
- `docs validate --strict` currently exits 1 by design; not enabled.

## Pending

1. Fix the 6 `DOCSTRING_MISSING_RETURN`/`Yields` errors.
2. Review `DOCSTRING_UNKNOWN_RAISE` and missing-`Raises` warnings.
3. Add a non-blocking `make docs-validate` target with
   `--skip-short-docstrings --json`.
4. After clean, make `--strict --skip-short-docstrings` blocking.
5. QGIS 3D WP4–WP5, drillhole Z decision, P1 signal paths, translations.

## Notes

- `examples/sample_data/MURALLA.qgs`, its `.qgs~`/`.bak` copies and
  `mdearea_bgis.tif/.wld` remain local artifacts and were not committed.
