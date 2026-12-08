# Implementation Plan: Result Hand-off — Structural Attitudes & 3D Map View (in QGIS)

**Phase**: post-v3.10.0 backlog (candidate v3.11.x)
**Status**: ✅ **Phase A implemented 2026-12-08** (attitude export: `dip_dir`/`dip`/`strike` + `source_point`); Phase B/C pending. Original scope confirmed 2026-10-11.
**Created**: 2026-10-11
**Origin**: ecosystem deep scan — `.agent-state/history/ecosystem_comparison_2026-10-11.md`
**References (verified)**: `core/domain/entities.py:46-66` (`StructureMeasurement`),
`core/services/structure_service.py:121,139` (source `point` dropped here),
`gui/adapters/structure_extractor.py:30-131` (`SectionContext`/`detach_structures`),
`exporters/profile_exporters.py:171-278` (`StructureVectorExporter`),
`core/services/export/handlers/structures.py:32-90` (`export_structures`),
`exporters/__init__.py:54-81` (`get_exporter`), `core/utils/parsing.py:32` (`parse_strike`),
`core/utils/spatial.py` (`calculate_apparent_dip`, `calculate_line_azimuth`).
**Orientation theory** (2026-12-08): [`docs/research/strike_dip_planar_conventions.md`](../research/strike_dip_planar_conventions.md)
— fundamentals, full conversion matrix, cardinal-centre pitfall, and a code audit of the strike/dip pipeline.

---

## 0. Executive summary

**Visualization stays entirely within QGIS** — the 2D map canvas, QGIS's native **3D Map
View**, and existing QGIS stereonet plugins (Stereonet, GeoStereonet, qgSurf). SecInterp's
role is therefore to produce the right **layers and fields** so QGIS and its plugins can
render the results — **not** to build a viewer, and **not** to depend on standalone
external Python tools.

The 2026 ecosystem scan shows stereonet analysis and 3D geological modelling are
**crowded and mature** markets, while SecInterp's defensible moat is its **integrated 2D
section workflow**. This plan therefore adds **interoperation exports** (QGIS layers) and
a **3D scene hand-off**, rather than reimplementing a stereonet or a 3D modelling engine.

Two deliverables:

- **Phase A — Structural attitude export**: emit the measurements (true dip + dip
  direction, strike) as a **QGIS layer** (GeoPackage) + CSV, consumable by a QGIS
  stereonet plugin. Visualization happens in QGIS.
- **Phase B — QGIS 3D Map View hand-off**: make the Z-aware exports render correctly in
  QGIS's native **3D Map View** — 3D styling + scene setup (terrain, vertical scale).

**Out of scope**: an in-plugin stereonet viewer; external standalone visualization tools;
any 3D modelling engine (GemPy/LoopStructural — model building, not visualization).

---

## 1. Verified technical context

| Fact | Source |
|---|---|
| `StructureMeasurement` carries `distance, elevation, apparent_dip, original_dip, original_strike, attributes` — **no source (x,y), no rake** | `core/domain/entities.py:46-66` |
| The source measurement `point` (map `(x,y)`) is available at extraction and **discarded** when the DTO is built | `structure_service.py:121` (in) vs `:139` (out) |
| The extractor already produces `{"point": (x,y), "attributes": {...}}` + `line_azimuth` | `structure_extractor.py:38-46,110-131` |
| `StructureVectorExporter` writes only `app_dip`, `dist`, `elev` (+ original attrs) — **dip/strike are not exported** | `profile_exporters.py:243-246` |
| `export_structures` writes `structural_profile.csv` (`dist, apparent_dip`) + a vector file | `handlers/structures.py:53-81` |
| `get_exporter` dispatches by **file extension** (`.csv`, `.gpkg`, `.shp`, `.dxf`…) | `exporters/__init__.py:54-81` |
| Strike is parsed to an **azimuth 0–360** (quadrant notation supported) | `core/utils/parsing.py:9-40` |
| `parse_dip` returns the **cardinal centre** for the dip direction (`22° SW → 225`), **not** the perpendicular (`255`) | observed via `parse_dip` on the sample |
| The sample DB is **Latin-1**: misread as UTF-8 the `°` corrupts and `parse_strike` **silently returns the bare number** (`N 15° W → 15`, not `345`) | observed: latin-1 → 345, utf-8-replace → 15 |

**Consequence**: Phase A needs only a small, non-breaking DTO/field extension.
Phase B needs source map coordinates, which currently do **not** reach `core/` —
a design decision (see §4 and §8-Q3).

---

## 2. Scope

**In scope**
- A new **structural attitude export** (GeoPackage + CSV) with true dip, strike and
  dip-direction, ready for a QGIS stereonet plugin.
- **QGIS 3D Map View hand-off**: 3D styling (QML) and scene setup (terrain, vertical
  scale) for the existing Z-aware exports.
- Documentation of the formats + tests.

**Out of scope**
- An in-plugin stereonet renderer; fold-axis / kinematic analysis.
- Any 3D modelling engine or 3D scene view inside the plugin.
- Fault rake / slickenline kinematics (not in the current data model — see §7).

---

## 3. Phase A — Structural attitude export (feeds a QGIS stereonet plugin)

**Goal**: one click produces the attitudes as a **QGIS layer** (GeoPackage) + CSV that a
QGIS stereonet plugin (Stereonet / GeoStereonet / qgSurf) reads directly. Visualization
stays in QGIS.

**Design**
- Extend `StructureMeasurement` with an **optional** `source_point: tuple[float, float] | None = None`
  (backward-compatible; existing constructors keep working).
- Populate it in `structure_service._process_single_structure` (`:139`) from the
  `point` already in hand (`:121`).
- Add `dip`, `strike`, `dip_dir` columns to `StructureVectorExporter._create_structure_fields`
  (`:243-246`). **Orientation rule confirmed by the user (2026-10-11, from
  `basedatosestruct_clean.csv`)**:
  - `RUMBO`/`STRIKE` = **strike azimuth** (`N 15° W → 345`).
  - `ECHADO` = **dip angle + dip-direction label** (`22° SW → dip 22, on the SW side`).
  - The **dip direction is perpendicular to the strike**: `dip_dir = strike ∓ 90`, picking
    the sign so it lands on the side the label names —
    `N15W (345) dipping SW → 345 − 90 = 255`; dipping NE → `345 + 90 = 75`.
  - So `dip_dir` is **derived** from `strike` + the dip-direction label; when the source
    provides a numeric dip direction instead, use it directly.
  - ⚠️ the numeric `DIP` column in the sample (`45`) disagrees with `ECHADO` (`22`); the
    **text dip (`22`) is authoritative**.
  - ⚠️ **Do not use `parse_dip`'s dip-direction azimuth** — it returns the **cardinal
    centre** (`22° SW → 225`), not the perpendicular. Use the label only to choose the
    `±90` side and compute `dip_dir` from the strike.
  - ⚠️ **Encoding**: the sample `basedatosestruct.csv` is **Latin-1** (the `_clean` variant
    has the `°` double-mangled to `ø`). Misread as UTF-8, `parse_strike` **silently
    returns the wrong azimuth** (`N 15° W → 15` instead of `345`). The import must use the
    correct encoding; consider hardening `parse_strike` to refuse a quadrant that lost its
    E/W (or to strip U+FFFD).
- **Canonical case (confirmed 2026-12-08)** — `N 15° W / 22° SW → (strike 345, dip 22,
  dip_dir 255)`. The two dip directions perpendicular to `N15W` are `75` (NE) and `255`
  (SW); the `SW` label selects `255`. Equivalently: dip/dip-direction `22/255`, RHR
  strike/dip `165/22` (`165 + 90 = 255`). This is the reference fixture for the unit
  tests; see [`strike_dip_planar_conventions.md`](../research/strike_dip_planar_conventions.md) §3.4.
- Output a `dip_dir` + `dip` pair as the **primary** orientation (what a QGIS stereonet
  plugin plots), with `strike` kept as an auxiliary column.
- Output **both** a CSV and a GeoPackage point layer (confirmed), with the same columns.
- **Depends on** `docs/plans/implementation_plan_structural_parser.md` (full notation coverage:
  quadrants, numeric dip/dip-dir, encoding) — Phase A consumes what that parser produces.
- Add a `structural_attitudes.csv` writer alongside `structural_profile.csv`
  (`handlers/structures.py`), with a header the tools map without renaming:

  | Column | For | Meaning |
  |---|---|---|
  | `dip_dir` | QGIS stereonet plugin | Dip direction (azimuth, 0–360) |
  | `dip` | QGIS stereonet plugin | True dip (0–90) |
  | `strike` | auxiliary | Strike azimuth (0–360) |
  | `app_dip` | cross-check | Apparent dip on the section |
  | `dist`, `elev` | traceability | Section space |
  | `x`, `y` | traceability | Source coordinates (CRS = source layer) |
  | *(original attrs)* | provenance | Hole/feature id, unit, etc. |

**Files**
- `core/domain/entities.py` — `source_point` field.
- `core/services/structure_service.py` — populate `source_point`.
- `exporters/profile_exporters.py` — attitude columns.
- `core/services/export/handlers/structures.py` — `structural_attitudes.csv`.
- `docs/` — a short "Interoperability" note (path TBD, §8-Q5).

**Tests**
- `tests/core/` — `StructureMeasurement` keeps `initializer` compatibility;
  `dip_dir` conversion.
- `tests/exporters/` — the CSV/GeoPackage carries `dip_dir/dip/strike/x/y`.
- A round-trip assertion: the emitted header matches the documented stereonet-plugin
  contract.

**Implementation steps (✅ implemented 2026-12-08)**

1. `core/domain/entities.py` — add `dip_dir: float | None = None` and
   `source_point: tuple[float, float] | None = None` to `StructureMeasurement`
   (default `None`, backward-compatible).
2. `core/utils/parsing.py` — add a pure helper
   `dip_direction_from_strike(strike: float, label: str | None) -> float | None`
   that returns `(strike ± 90) mod 360`, choosing the candidate whose quadrant
   matches `label`; fall back to a numeric dip-direction column when provided.
   Do **not** return `cardinal_to_azimuth(label)`.
3. `core/services/structure_service.py` — populate `source_point` from the `point`
   already in hand (`:121`) and set `dip_dir` via the new helper.
4. `exporters/profile_exporters.py` — add `dip`, `strike`, `dip_dir`, `x`, `y`
   to `_create_structure_fields` and populate them.
5. `core/services/export/handlers/structures.py` — add a `structural_attitudes.csv`
   writer (header `dip_dir,dip,strike,app_dip,dist,elev,x,y,...`) alongside
   `structural_profile.csv`, and route the attitude columns into the vector exporter.
6. Encoding — pin the CSV encoding (Latin-1 for `basedatosestruct.csv`; strip U+FFFD),
   and harden `parse_strike` to return `None` when a quadrant loses its E/W.
7. Tests — quadrant→azimuth table (`NθE/SθE/SθW/NθW`), the canonical fixture
   (`N15W/22SW → 345, 22, 255`), signed apparent-dip boundaries
   (`A = α ± 90 → ±δ`, `A = α → 0`), and the emitted-header round-trip.
8. Docs — a short "Interoperability" note (Phase C) documenting the column contract.

> Order vs Phase B: per §8-Q4 the 3D items ship first; these Phase A steps are ready
> to execute immediately when the session picks them up.

---

## 4. Phase B — QGIS 3D Map View hand-off

**Context**: the 3D workflow actually in use is SecInterp's Z-aware export loaded in
QGIS's native **3D Map View**, not an external modeller. What exists today:

| Export | Geometry | Style | 3D Map View state |
|---|---|---|---|
| Interpretations (`Interpretation3DExporter`) | `PolygonZ` projected onto the section plane | `.qml` with a **rule-based 3D renderer** per unit | renders per-unit in 3D |
| Drillhole traces / intervals (`Drillhole*3DExporter`) | `LineStringZ` (traces and intervals) | **no `.qml`** | thin default lines, no 3D symbol |

**Goal**: make "SecInterp export → open 3D Map View" a one-step, coherent result.

**Confirmed scope** (from the user, 2026-10-11: *both* layer types; missing = **styles,
terrain, vertical scale**; extrusion **yes**):

- **B1 — 3D styles.** Interpretations already ship a 3D `.qml`; give the **drillhole**
  traces/intervals the same treatment — a `.qml` with `QgsLine3DSymbol` (tube width),
  intervals coloured by `unit`. (`Drillhole*3DExporter` currently emit **no style**.)
- **B2 — 3D scene setup.** Terrain from the project DEM + a defined **vertical scale**,
  so the exported layers open in the 3D Map View without hand-configuring the canvas.
  **Design confirmed 2026-10-11 (option a)**: a **GUI action** that builds/updates a
  `Qgs3DMapSettings` scene in the **current project** (not a `.qgz`/scene template).
- **B3 — Extrusion thickness.** Give interpretation "slabs" a width so they read as 3D
  bodies instead of co-planar section polygons.
- **B4 — VE consistency.** `Interpretation3DExporter` hardcodes `vert_exag=1.0`
  (`_collect_projected_features`, `:385`); align/document the interaction with B2's
  vertical scale.

**Acceptance criteria (validated on `examples/sample_data/`)**

Project `MURALLA.qgs` (DEM `mdearea.tif`, line `secc1.shp`, geology `geologia.shp`,
structures `pts.shp`, drillhole CSVs `DrillCollar/DrillsurveySummary/DillLith/…`):

1. Drillhole 3D exports (traces + intervals, real and projected) come with a `.qml`
   whose 3D symbol is a visible tube; intervals differ per `unit`.
2. One action opens/shows a 3D Map View with `mdearea.tif` as terrain and the exported
   layers, at the configured vertical scale.
3. Interpretation 3D polygons render per-unit and (when enabled) carry the extrusion
   thickness.
4. `ruff`/`mypy`/`unittest` green; no `qgis` import added to `core/`.

> Cleanup while here: `Interpretation3DExporter._write_shapefile` builds an unused
> `SaveVectorOptions(driverName="ESRI Shapefile")` and then delegates to
> `create_vector_writer` (driver by extension) — dead code.

### 4.1 Out of scope — External 3D modelling (GemPy / LoopStructural)

**Not needed for visualization** (which stays in QGIS). Only if **building** models is
wanted later: emit GemPy/LoopStructural inputs (`orientations` `X, Y, Z, azimuth, dip,
polarity`; `surface_points` `X, Y, Z, formation`) from the source data. That needs source
map coordinates, which are dropped before `core/` (`structure_service.py:121`→`:139`) —
the same `source_point` extension as Phase A, plus a GUI adapter for the geology
interfaces.

---

## 5. Phase C — optional (only if approved)

- A **field-mapping note** and a short "export → open in the stereonet plugin" checklist
  in the UI/Help.
- A **docs page** "Interoperability" listing the supported hand-offs (QGIS stereonet
  plugins; QGIS 3D Map View) and the exact columns/fields.
- Round-trip note: what SecInterp can **import back** (nothing, for now).

---

## 6. QA & gates

- Core stays QGIS-free; no new `qgis` import in `core/` (test `tests/core` runs without QGIS).
- `ruff check`/`format` clean; `make mypy` (core + exporters) stays green; CC ≤ 10.
- `unittest discover tests` green; new unit tests for the conversion + export fields.
- i18n: any new user-facing string wrapped/translated (14 languages).
- Documentation gate: `check_docs` + vault mirrors (`sync_vault_mirrors.sh`).

---

## 7. Risks

| Risk | Mitigation |
|---|---|
| Strike/dip-direction sign (which side the label names) | Derive `dip_dir = strike ∓ 90` from the label; validate on a real dataset; document |
| Silent wrong strike from CSV encoding mangling | Declare the encoding (Latin-1 vs UTF-8); harden `parse_strike` to refuse a quadrant that lost its E/W |
| No rake/fault kinematics in the model | State the limitation; qgSurf fault plotting not covered in v1 |
| GemPy/LoopStructural input drift across versions | Pin the documented columns; keep the CSV, not a bespoke binary format |
| Scope creep into a real stereonet/3D engine | Explicit non-goals (§2); interop only |
| Source-CRS/units mismatch for 3D | Document; emit in the source CRS; no silent reprojection |

---

## 8. Open questions (need approval before Phase A code)

1. **Scope** — *settled 2026-10-11*: visualization stays **entirely in QGIS** (canvas,
   3D Map View, existing stereonet plugins); SecInterp only produces layers/fields.
2. **Orientation semantics** — *resolved 2026-10-11, re-confirmed 2026-12-08*:
   `RUMBO N15W` → strike 345; `ECHADO 22 SW` → dip 22. **Dip direction is perpendicular
   to strike**: `dip_dir = strike − 90` on the SW side (`345 − 90 = 255`) or
   `strike + 90` on the NE side (`= 75`), chosen by the label. Export uses
   **dip + dip_dir** as the primary pair (strike auxiliary); the text dip is authoritative
   over the numeric column. Canonical fixture: `N15W/22SW → (345, 22, 255)` — see
   [`strike_dip_planar_conventions.md`](../research/strike_dip_planar_conventions.md).
3. **Source coords** — *answered 2026-10-11*: **extend the core DTO** with `source_point`.
4. **Priority** — *settled 2026-10-11*: build the **3D Map View** items first
   (B1 → B3 → B2 → B4, see §9), then Phase A (stereonet). All four 3D items are wanted.
5. **Deliverable format** — *answered 2026-10-11*: **both** CSV and GeoPackage.
6. **Version target**: v3.11.x, or fold into the next feature release?
7. **3D scope** — *answered 2026-10-11*: both layer types; missing = **styles, terrain,
   vertical scale**; **extrusion wanted**. Remaining design choice: B2 as a **GUI action
   that builds/updates the live 3D scene** vs. shipping a `.qgz`/scene template — which?

> Scope settled 2026-10-11; the plan is **saved for future implementation**. Per the
> @architect role, no code is written until a session picks it up.

---

## 9. Resume checklist (future session)

Suggested order when implementation starts (all 3D items wanted; stereonet after):

1. **B1 — drillhole 3D styles** (smallest, no UI, testable): in
   `exporters/drillhole_3d_exporter.py`, emit a `.qml` with `QgsLine3DSymbol` (tube
   width); intervals coloured by `unit`. Validate on `examples/sample_data`.
2. **B3 — interpretation extrusion thickness** (new export option).
3. **B2 — 3D scene action** (GUI): terrain from the project DEM + vertical scale.
4. **B4 — VE consistency** with B2.
5. **Phase A — attitudes export**: `dip`/`dip_dir`, CSV + GeoPackage, `source_point`
   added to the core DTO.

Key entry points: `exporters/*_3d_exporter.py`,
`core/services/export/handlers/{interpretations,drillholes_3d,structures}.py`,
`get_exporter` (`exporters/__init__.py`). No `qgis` import in `core/`.
