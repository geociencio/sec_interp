# Next Steps (Updated 2026-11-30)

**Session closed**: `tooling_0181_1211_baseline` — see
[`docs/maintenance/session_2026-11-30_tooling_0181_1211_baseline.md`](../../../docs/maintenance/session_2026-11-30_tooling_0181_1211_baseline.md).

## ✅ Current state

- **Tooling (2026-11-30)**: `qgis-manage 0.18.1` and
  `qgis-plugin-analyzer 1.21.1` adopted; no plugin-runtime change.
- **Docstring gate (2026-11-30)**: `docs validate` reports **847 default errors /
  63 warnings**, or **6 errors / 25 warnings** with `--skip-short-docstrings`.
  `.docs-baseline.json` (31 findings) and `make docs-validate --strict` are active.
  Report:
  [`docs/research/qgis_plugin_analyzer_1.20_docstring_audit.md`](../../../docs/research/qgis_plugin_analyzer_1.20_docstring_audit.md).
- **Docs/design (2026-11-01)**: `uv_modernization_guide.md` rewritten against the
  real QGIS/uv constraints; `docs/research/blendergis_export_design.md` defines the
  `SectionFrame`, 3D layer contract and BlenderGIS bundle.
- **QGIS 3D WP0–WP3 merged (2026-11-18)**: `SectionFrame`; 3D topography,
  geology and structures; drillhole 3D QML, interpretation extrusion and
  section-layer styles; “Export complete 3D section” + `section_3d.json`.
  Merged in PRs #5, #6 and #7. **WP4 (scene) and WP5 (VE consistency) pending.**
- **v3.12.1 published on GitHub (2026-11-01)**: 844 local OK (2 skipped), Docker
  exit 0, `dist/sec_interp.3.12.1.zip` (342 files, 2.4 MB, SHA256
  `9b835bc76bd8a28f80c583a01bc89976d4838af2196a5beebc4ca969fc0bc8aa`), zero
  portal warnings; tag `v3.12.1`; GitHub release *Latest*:
  <https://github.com/geociencio/sec_interp/releases/tag/v3.12.1>. **Validated and
  approved on the QGIS repository; the feed now serves 3.12.1**.
- **P0 signal idempotency implemented**: `SymbologyTab.connect_signals()` now
  disconnects its 15 internal `changed.emit` links and the unit-reset button
  before reconnecting, without dropping external `changed` receivers.
  `UnitsEditorMixin.disconnect_unit_signals()` added.
- **Tests**: **857 local OK** (2 real-Qt skipped); full `make docker-test`
  **exit 0** (43 + 295 + 40 + 373 + 78); real-Qt idempotency tests **2/2 OK**
  (one `changed` emission and one reset after two `connect_signals` calls).
- **Analyzer**: `qgis-plugin-analyzer>=1.21.1` adopted. `docs validate` audit:
  **847 default errors / 63 warnings**, and **6 errors / 25 warnings** with
  `--skip-short-docstrings` (see
  [`docs/research/qgis_plugin_analyzer_1.20_docstring_audit.md`](../../../docs/research/qgis_plugin_analyzer_1.20_docstring_audit.md)).
  1.21 adds JSON baselines and `# noqa: DOCSTRING_*` for incremental adoption.
  `.docs-baseline.json` (31 findings) and `make docs-validate` are now in place;
  1.21.1 fixed the null-key baseline bug (issue #2 closed).
  On this repo:
  **12 unmatched signal paths** (down from 16): six `PreviewSidePanel`
  connections in `main_dialog.py` and six `task.*` connections in
  `preview_task_orchestrator.py`. R4–R6 are fixed in 1.19.2; these remaining
  paths are lifetime/P1 candidates, not the P0 duplicate-connection bug.
- **Upstream issue**: <https://github.com/geociencio/qgis-plugin-analyzer/issues/1>
  (R1 fixed in 1.19.1; R4–R6 fixed in 1.19.2; verify/close the issue).
- **Smoke test**: QGIS 4.2.2 offscreen, `MURALLA.qgs`, MCP fork 0.15.1:
  status → open → preview → ready → results → export **PASS**; PNG 1872×900,
  130,248 B. Preview: 430 topo points, 9 geology segments, 9 structures,
  10 drillholes, 92 ms.
- **Gates**: ruff check/format, direct flake8, mypy (107 files),
  `qgis-validate`, i18n (6), security (0 findings), Qt6 (0), CC PASS,
  `check_docs` (37), `forge metrics validate`, `git diff --check`.
- **3.12.1 is live on the QGIS repository** (marked QGIS 4 Ready); 3.12.0 remains
  available as the previous version.

## 📌 Pending

0. **v3.12.1 portal approval** — ✅ validated/approved; the plugin feed serves
   3.12.1. No action required.
1. **Review the 12 remaining signal paths (P1)**: six `PreviewSidePanel`
   connections in `main_dialog.py` and six `task.*` connections in
   `preview_task_orchestrator.py`; move the panel wiring to `SignalManager` and
   the task wiring into the orchestrator lifecycle, with matching reconnects.
2. **P1 optional**: move the six `PreviewSidePanel` connections into
   `SignalManager` and `SectionFeatureSelector` wiring into
   `SectionPage.connect_signals()`; never add a disconnect without a matching
   reconnect on `run()`.
3. **Manual UI click test**: open/close/reopen the dialog and press “Reset unit
   styles”; the one-emission/one-reset behavior is already covered by the
   real-Qt integration test.
4. **`uv` 0.12.10 → 0.13.0** — blocked by pacman (Manjaro stable serves 0.12.10).
5. **Interop §9** — start with **B1** (drillhole 3D styles) → B3 → B2 → B4 →
   Phase A: `docs/plans/implementation_plan_interop_stereonet_3d.md`.
6. **Optional docs i18n** — native review of the machine-assisted translations;
   refresh `help/html` with `make docs` (`USER_GUIDE` fr 28 % / de 18 %).

7. **QGIS 3D WP4** — scene action with DEM, vertical scale and cross-section camera.
8. **QGIS 3D WP5** — coherent VE between terrain and vectors.
9. **Drillhole Z audit follow-up** — decide whether collar elevation or DEM is
   authoritative; the exported intervals use DEM (start Z 329–564 m) while
   `Elevation (m)` is 2110–2225 m. Apply a visible 3D line renderer (20–30 m).
10. **BlenderGIS export P0** — add `SectionFrame`, 3D topography/geology/structures,
   SHP bundle + manifest, metric CRS, per-unit geology, and a Blender 4.x smoke test
   (`docs/research/blendergis_export_design.md`).
11. **Docstring cleanup** — baseline gate is active (`make docs-validate`);
    fix the 6 `DOCSTRING_MISSING_RETURN`/`Yields` entries and remove them from
    the baseline. Review the 5 `DOCSTRING_UNKNOWN_RAISE` warnings.
12. **Close qgis-plugin-analyzer issue #1** — R4–R6 are fixed in 1.19.2; verify the
   remaining 12 paths and close/update the issue.

## 🧾 Remaining debt (documented, non-blocking)

- **Analyzer**: 37 issues (20 `GOD_OBJECT`, 9 `MISSING_DOCSTRING`,
  4 `NON_PYTHONIC_LOOP`, 2 `POTENTIAL_MISSING_SLOT`, 1 `SPAGHETTI_CODE`,
  1 `UNPRECISE_LAYER`).
- **`ProfileController` GOD_OBJECT** (21 attributes) — deferred.
- **Upstream `qgis-manage`**: `clean` deletes tracked `*.cpg`; `profiles list`
  only enumerates QGIS 3; deploy manifest is neutral/slower on small plugins.
- **Framework pytest**: `.agent/tests` cannot run (pytest not installed); the
  workflow step is skipped, `conftest.py` remains.
- **`make flake8` in this sandbox**: the target writes to `/dev/stdout` and
  fails with `OSError: [Errno 6]`; run the same flake8 command without
  `--output-file`, or use it in CI.

## 🖥️ Environment notes

- The QGIS 4 profile now loads the **SecInterp MCP fork 0.15.1** (symlink to
  `tools/qgis_mcp/qgis_mcp_plugin`). The previous upstream 0.15.2 copy is backed
  up as `qgis_mcp_plugin.upstream-0.15.2-20261101121222`.
- The MCP server autostart was disabled after the smoke test; start it from the
  QGIS MCP dock when running `/smoke-qgis4`.
- QGIS was stopped after the test; port `9877` is closed.
- `docs/source/images/sec_interp_icon.svg` was already modified before this
  session and was not touched.

## 🚀 How to resume

1. Run `/start-session` to refresh `AI_CONTEXT.md` and read this file.
2. Choose one:
   - prepare release **3.12.1** (recommended), or
   - review the 12 remaining signal paths (P1), or
   - implement the BlenderGIS P0 export, or
   - interop §9 **B1**.
3. For local gates: `export MYPY_CACHE_DIR=$PWD/.mypy_cache` before `make mypy`
   (sandbox only), and `UV_CACHE_DIR=/tmp/uv-cache-secinterp` for `uv`.
4. Before closing: `/close-session` and confirm the release gate is green.
