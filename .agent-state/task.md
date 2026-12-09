# Active Task Board (Updated 2026-11-18)

> Historial detallado: `.agent-state/history/tasks/` y `docs/maintenance/`.
> Este tablero solo refleja el estado activo; las sesiones cerradas no se acumulan aquí.

## 🎯 Foco actual: post-release 3.12.0 / polish 3.12.1

- [x] **Release 3.12.1 publicado en GitHub (2026-11-01)** — bump, changelog, notas, README, icono 128×128 y `about`; 844 tests, Docker OK, ZIP 342 files validado sin warnings, tag `v3.12.1`, release *Latest*.
- [x] **3.12.1 validado y aprobado en el portal QGIS (2026-11-06)** — el feed oficial ya sirve 3.12.1.
- [x] **QGIS 3D WP0–WP3 (2026-11-18)** — `SectionFrame`, capas 3D, estilos/extrusión, toggle y manifiesto; mergeado en `main` vía PRs #5–#7. WP4/WP5 pendientes.
- [x] **Phase A actitudes estructurales (2026-12-08)** — `dip_dir` + `source_point` en `StructureMeasurement`; `dip_direction_from_strike()`; columnas `dip/strike/dip_dir/x/y`; `structural_attitudes.csv`; `parse_strike` fail-loud; 869 tests. Mergeado en PR #8 (`a18fd01c`).
- [x] **Documentación y diseño (2026-11-01)** — `uv_modernization_guide.md` reescrita; `docs/research/blendergis_export_design.md` con `SectionFrame`, bundle SHP, manifiesto y criterios de aceptación.
- [x] **`qgis-manage` 0.10.0 → 0.18.1** — lock/sync; el análisis histórico está en `docs/research/qgis_manage_0.12.0_analysis.md`. 0.15 añadió `validate --zip`, auditoría del ZIP, normalización de permisos y `security --portal`; 0.16 elimina `click` y deja cero dependencias de runtime; 0.16.1 corrigió manifiesto de deploy, `clean`, `bump` SemVer, README de artefacto y `classFactory`; 0.16.2 añadió ZIP reproducible, hooks por AST, dry-run, swap atómico y compile ordenado; 0.17.0 refactorizó PathPolicy/Deploy/Package; 0.18.1 añade `docs validate` (analyzer 1.20) y docstrings propios completos; CLI/exit codes estables.
- [x] **Makefile/CI** — `compile` con `--type` repetible y `--jobs` (recursos solo si cambian); `clean` propio que preserva `resources.py` y `examples/sample_data/*.cpg`; `zip --repo-check`; `docker-test` usa `uv run python` en el post-paso. La automatización de release por cola fue retirada.
- [x] **Config** — `[tool.qgis-manager]` (`qgis_version=4`, `max_backups=1`, `auto_compile=false`); `.qgis-manage/` ignorado en Git y `.qgisignore`.
- [x] **Gates 2026-10-25** — 839 tests locales OK; Docker OK; ruff/format/mypy/check_docs/i18n/security PASS; Qt6 0; CC PASS; 37 issues; docstring 99.1 %.
- [x] **Icono actualizado** — `icon.png` 128×128 desde `docs/source/images/sec_interp_icon.svg`; paquete nuevo valida sin warnings.
- [x] **Sistema agéntico** — skill `qgis-release`, `make flake8` bloqueante (perímetro del portal), `make portal-check` delegado en `qgis-manage validate --zip` (0.15) e integrado en `make zip`; `make security-scan` usa `qgis-manage security --portal`; `qgis-analyzer` 1.18 con `--exclude`/`--flake8`/`security --tools`.
- [x] **Automatización de cola retirada** — eliminados `.release-queue.json`, `scripts/next_scheduled_release.py` y `.github/workflows/scheduled-release.yml`; 3.12.0 en adelante se publican a mano desde `main`.
- [x] **Release 3.12.0 publicado en GitHub** — bump/changelog/notas/README, gates verdes, ZIP 3.12.0, commit `4f7cb048`, tag `v3.12.0`, GitHub Release *Latest*.
- [x] **`about` ampliado** — descripción detallada para revisores (entradas, salidas, QGIS/Qt, sin dependencias, licencia y enlaces); validada con qgis-manage.
- [x] **v3.12.0 activo en el portal QGIS (2026-10-28)** — <https://plugins.qgis.org/plugins/sec_interp/>, marcado **QGIS 4 Ready**. El artefacto publicado aún tiene F811/E402 y el icono 23×24; Flake8 es informativo, así que fue aceptado. 3.12.1 queda como polish (lint limpio + icono 128×128).
- [x] **Capturas USER_GUIDE 3.12.0** — 22 figuras integradas (sidebar de 6 entradas, Symbology/Interpretation), `ui_main_dialog_v26` y los `workflow_*` retirados, catálogo es al 100 %; staging en `docs/source/images_v3.12.0/` (ignorado).
- [x] **P0 idempotencia de señales (2026-11-01)** — `SymbologyTab`/`UnitsEditorMixin` corregidos; 15 `changed.emit` + botón reset ya no se acumulan; 844 tests locales, Docker exit 0, integración Qt 2/2; analyzer 27→16 unmatched (los 16 restantes son R3/R5/R6 upstream).
- [x] **`qgis-plugin-analyzer` 1.21.1** — dependencia/lock actualizados; `docs validate` auditado: 847 errores por defecto, 6 con `--skip-short-docstrings`; baseline/noqa disponibles; issue #2 corregido. Informe en `docs/research/qgis_plugin_analyzer_1.20_docstring_audit.md`.
- [x] **Smoke test QGIS 4.2.2 (2026-11-01)** — `MURALLA.qgs`, MCP fork 0.15.1: status/open/preview/ready/results/export **PASS**; PNG 1872×900, 130 248 B.

## 📌 Pendientes del proyecto

- [ ] **Capa de puntos en CRS de mapa** — para plugins de estereografía que exigen geometría de puntos (el vector actual es de sección).
- [ ] **Phase C interoperabilidad** — nota/checklist del contrato de columnas.
- [ ] **QGIS 3D WP4–WP5** — escena con DEM/VE/cámara de sección y consistencia de escala vertical.
- [ ] **Auditoría Z de drillholes** — decidir collar vs DEM; la Z actual parte del DEM (329–564 m), no de `Elevation (m)` (2110–2225 m).
- [ ] **BlenderGIS export P0** — `SectionFrame`, capas 3D de topografía/geología/estructuras, bundle SHP + manifiesto, CRS métrico y smoke test Blender 4.x.
- [x] **Docstring baseline** — `.docs-baseline.json` (31 findings) + `make docs-validate` con `--strict`; baseline nativo y auto-regeneración operativa en 1.21.1.
- [ ] **Docstrings** — corregir los 6 `DOCSTRING_MISSING_RETURN`/`Yields` y revisar los `DOCSTRING_UNKNOWN_RAISE`; después regenerar el baseline.
- [ ] **Cerrar issue #1 de qgis-plugin-analyzer** — R4–R6 corregidos; verificar y cerrar con 1.20.0.
- [ ] **Revisar las 12 rutas de señal restantes (P1)** — seis `PreviewSidePanel` + seis `task.*`; mover a `SignalManager`/ciclo de vida del orquestador.
- [ ] **P1 opcional** — mover las conexiones de `PreviewSidePanel` y `SectionFeatureSelector` a `SignalManager`/`SectionPage` para cerrar el ciclo de vida.
- [ ] **Prueba manual UI** — abrir/cerrar/reabrir y pulsar reset; la emisión única ya está cubierta por la integración Qt real.
- [ ] **`uv` 0.12.10 → 0.13.0** — bloqueado por pacman (Manjaro stable sirve 0.12.10).
- [ ] **Interop §9** — empezar por **B1** (estilos 3D de sondeo) → B3 → B2 → B4 → Fase A.
- [ ] **Opcional** — revisión nativa de traducciones; refrescar `help/html` con `make docs`.

## ✅ Cerrado recientemente (2026-10-24/25)

- [x] **Tooling: `qgis-manage` 0.15.0** — ver arriba; 3.12.0 ya está publicado en GitHub y en el portal.
- [x] **Core QGIS-agnostic** — `core/` sin imports QGIS/PyQt; puertos de i18n/settings y factory de map settings inyectados; allowlist vacía; mergeado en `main` (`af0bfbbb`).
- [x] **Documentación** — walkthrough v2 consolidada, arquitectura pública reconstruida y análisis técnico v3.11.0 publicado.
- [x] **Interpretation settings tab** — `InterpretationPage` movida a `SettingsPage`; sidebar 7 → 6; alias `page_interpretation` conservado; mergeada en `main` (`1cc2c105`).
- [x] **Validación manual QGIS 4** — selector desplegado y probado: `secc1.shp` muestra 4 de 7 líneas; preview, LOD, export y persistencia OK.
- [x] **`section_feature_id` fix** — selector `fid — label` con filtro de 2 vértices; propagación a topo/geología/estructuras/sondajes, LOD y tasks async; mergeado en `main` (`83e86a2c`).
- [x] **`module_size_gate` PASS** — controller 465→295, geometry 598→69, preview factory 535→202, 3D exporter 472→155, preview renderer 438→335; 0 módulos >400.
- [x] **Portal QGIS** — v3.12.0 activa (2026-10-28), **QGIS 4 Ready**; v3.11.0 fue la anterior (2026-10-23).
- [x] **i18n** — 13 catálogos a 363 mensajes, 0 `unfinished`, `.qm` recompilados y gate `make i18n-check`.
- [x] **Compatibilidad QGIS 3.28 / Python 3.9** — sin `isinstance(x, A | B)` ni `zip(strict=...)`; gates estáticos y ruff `py39`.

## 🧹 Deuda no bloqueante

- `ProfileController` `GOD_OBJECT` (21 atributos) — diferido.
- Traducciones de documentación: `USER_GUIDE` fr (28 %) / de (18 %).
- Upstream `qgis-manage`: `--require-docs` asume `help/html/index.html`; `clean` borra `*.cpg` versionados; `profiles list` solo lista QGIS 3; manifiesto neutro en plugins pequeños.
- `.agent/tests` no se puede ejecutar (pytest eliminado del entorno).

## 🏁 Cerrado

- **Goal 1.1** — symbology/legend styling (v3.11.0).
- **Divergencia `legend_widget.py`** — resuelta por el merge de v3.11.0.
- **Adaptive VE (Goal 1.2)** — completo.
- **Goal 2 (tech debt)** — el estado actual es 37 hallazgos conocidos, CC PASS.
