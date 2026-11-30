# qgis-plugin-analyzer 1.20.0 — Docstring Audit

> **Date**: 2026-11-29
> **Analyzer**: 1.20.0
> **Scope**: all public Python items in `core/`, `exporters/`, `gui/` and `plugin/`
> **Status**: analysis only; no docstring rewrite yet
>
> **1.21.0 update (2026-11-30)**: `--check-types`, `Yields`, assert-raises,
> stable JSON baselines and `# noqa: DOCSTRING_*` were added. Default profile is
> now **847 errors / 63 warnings** (property handling); `--skip-short-docstrings`
> remains **6 errors / 25 warnings** (5 `Returns`, 1 `Yields`). Use
> `--generate-baseline` for incremental adoption. SecInterp now keeps a
> normalized 31-entry `.docs-baseline.json` and `make docs-validate`; the
> generated file had `section`/`expected` as `null`, which the 1.21 loader
> stringifies to `"None"` and therefore fails to match. The checked-in baseline
> normalizes those fields to `""` and auto-regeneration stays off.

## What 1.20.0 adds

`qgis-analyzer docs validate` checks the content of Google, NumPy and Sphinx
docstrings against the function signature and body:

- `Args` entries vs parameters;
- `Returns`/`Yields` vs return statements;
- `Raises` vs explicitly raised exceptions;
- `DOCSTRING_MISSING` for missing public docstrings.

It is independent of the quality score, `project_context.json` and
`RULES.md`; it does not change the existing analyzer findings.

```bash
uv run qgis-analyzer docs validate . --style google
uv run qgis-analyzer docs validate . --style google --skip-short-docstrings
uv run qgis-analyzer docs validate . --style google --strict
```

## Result

Default run (207 files, 1,081 public items):

| Code | Count |
| :--- | ---: |
| `DOCSTRING_UNDOCUMENTED_PARAM` | 612 |
| `DOCSTRING_MISSING_RETURN` | 246 |
| `DOCSTRING_MISSING_RAISES` | 22 |
| `DOCSTRING_MISSING` | 13 |
| `DOCSTRING_UNKNOWN_RAISE` | 5 |
| **Total errors** | **858** |
| **Warnings** | **40** |

With `--skip-short-docstrings` (summary-only docstrings are not treated as
incomplete):

| Code | Count |
| :--- | ---: |
| `DOCSTRING_MISSING_RETURN` | 6 |
| `DOCSTRING_UNKNOWN_RAISE` | 5 |
| `DOCSTRING_MISSING` | 13 warnings |
| `DOCSTRING_MISSING_RAISES` | 3 warnings |
| **Total errors** | **6** |
| **Warnings** | **21** |

The large default count is therefore dominated by short docstrings that have no
`Args`/`Returns` sections at all, not by incorrect existing sections.

## Remaining errors with `--skip-short-docstrings`

| File | Symbol | Finding |
| :--- | :--- | :--- |
| `core/performance_metrics.py` | `PerformanceMonitor.measure_operation` | Missing `Yields` |
| `exporters/profile_exporters.py` | `ProfileLineVectorExporter.export` | Missing `Returns` |
| `exporters/profile_exporters.py` | `GeologyVectorExporter.export` | Missing `Returns` |
| `exporters/profile_exporters.py` | `StructureVectorExporter.export` | Missing `Returns` |
| `exporters/profile_exporters.py` | `AxesVectorExporter.export` | Missing `Returns` |
| `gui/main_dialog.py` | `SecInterpDialog.show_dialog` | Missing `Returns` |

Warnings worth reviewing:

- 5 × `DOCSTRING_UNKNOWN_RAISE` in `core/validation/validators.py`
  (`ValidationError` documented but not directly raised in those helpers).
- `create_vector_writer` (`OSError`, `ValueError`) and
  `DrillholeExtractor.extract_context` (`ValidationError`) lack `Raises`.
- `BasePage.get_data` documents no `NotImplementedError`.
- Missing module docstrings in `__init__.py` files and the nested
  `topo_handler` in `ExportService._orchestrate_exports`.

## Most affected files (default run)

| Findings | File |
| ---: | :--- |
| 52 | `gui/preview_layer_factory.py` |
| 32 | `gui/preview_renderer_layers.py` |
| 26 | `gui/renderers/color_manager.py` |
| 22 | `core/validation/validators.py` |
| 22 | `exporters/interpretation_3d/geometry.py` |
| 22 | `gui/preview_layers/topography.py` |
| 21 | `gui/preview_renderer.py` |
| 20 | `gui/main_dialog_config.py` |

## Interpretation

- **Do not enable `--strict` yet**: 858 default errors would block every PR.
- The `--skip-short-docstrings` profile is a practical first gate: **6 errors**
  and 21 warnings, most of them legitimate missing `Returns`/`Raises`.
- `Ruff` D417 remains useful for missing `Args` entries but does not replace
  `docs validate` for `Returns`/`Raises`.
- `DOCSTRING_UNKNOWN_RAISE` needs manual review; the validator only sees direct
  `raise` statements, so framework/helper re-raises can be false positives.
- The 1.20.0 upgrade does not alter the quality score; the existing 37 analyzer
  issues remain the same.

## Recommended adoption

1. Fix the **6 errors** from `--skip-short-docstrings`.
2. Review the 5 `DOCSTRING_UNKNOWN_RAISE` and 3 missing-`Raises` warnings.
3. Add a **non-blocking** `make docs-validate` target using
   `--skip-short-docstrings --json` (artifact only).
4. Once clean, make `--strict --skip-short-docstrings` blocking.
5. Keep `--include-private` and the full default profile as periodic audits,
   not CI gates.
