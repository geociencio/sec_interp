# Session 2026-12-08 — Strike/Dip Research & Phase A Structural Attitudes

## Objective

Deep-dive the strike/dip and planar-convention theory, link it to the interop
plan, register the canonical `N15W/22SW → (345, 22, 255)` case, and implement
Phase A: export structural attitudes (`dip_dir`, `dip`, `strike`) plus the
source map coordinate.

## Result

- Research document written and committed:
  [`strike_dip_planar_conventions.md`](../research/strike_dip_planar_conventions.md).
- Interop plan linked to the research; canonical case registered in §3 and §8.
- **Phase A implemented and merged** via PR #8 (squash `a18fd01c`).
- **869 tests OK**; mypy 107 files, Ruff/Flake8/docs gate/CI green.
- No runtime/UI behaviour change beyond the new export fields and CSV.

## Changes

### Research & plan

- `docs/research/strike_dip_planar_conventions.md`: fundamentals of Azimuth,
  Quadrant, RHR and Dip/Dip-direction conventions; conversion matrix; the
  cardinal-centre pitfall; apparent-dip formula; lineation/rake boundary; audit
  of SecInterp's parsing pipeline.
- `docs/plans/implementation_plan_interop_stereonet_3d.md`: research reference,
  canonical fixture, 8 ready implementation steps; Phase A marked implemented.

### Phase A code

- `StructureMeasurement` gains `dip_dir: float | None` and
  `source_point: tuple[float, float] | None` (backward-compatible).
- `core/utils/parsing.py`:
  - new `dip_direction_from_strike()` snapping a label/cardinal to the strike
    perpendicular (never the cardinal centre);
  - `parse_strike` strips `U+FFFD` and rejects truncated quadrants
    (`N 15`, `N 15 X`) instead of returning a silent bare number.
- `StructureService` derives `dip_dir` and populates `source_point`.
- `StructureVectorExporter` adds `dip`, `strike`, `dip_dir`, `x`, `y`.
- `export_structures` writes `structural_attitudes.csv`
  (`dip_dir,dip,strike,app_dip,dist,elev,x,y` + original attributes).
- Tests: new conversion + attitudes-handler suites; structure-service and
  integration tests updated; 12 new tests total.

## Verification

- `PYTHONPATH=.. uv run python3 -m unittest discover tests`: 869 OK
  (2 skipped).
- `make mypy`: 107 files, clean.
- `make flake8`, `ruff check .`, `make docs-validate`, `forge validate`: clean.
- PR #8 CI: Docs Consistency, Lint & Style, Qt6, Docker tests, mypy — all pass.

## Pending

1. **Map-CRS point layer** for stereonet plugins that require point geometry
   (current vector output is section-space dip ticks with attitude attributes).
2. **Phase C** interoperability note/checklist.
3. **QGIS 3D WP4–WP5** (scene with DEM/VE/camera; VE consistency).
4. **Docstring cleanup**: the 6 `Returns`/`Yields` baseline entries.

## Notes

- `examples/sample_data/MURALLA.qgs` and its local `.qgs~`/`.bak`/TIFF
  artifacts remain untracked and untouched.
- No new runtime dependency.
