# Strike & Dip Conversions — The Fundamentals of Planar Conventions

> **Date**: 2026-12-08
> **Status**: research — no code changes
> **Scope**: planar orientation conventions, their conversions, and an audit of
> SecInterp's strike/dip handling against them.
> **Feeds**: `docs/plans/implementation_plan_interop_stereonet_3d.md` (Phase A,
> §3 and §8), `core/utils/parsing.py`, `core/utils/geology.py`,
> `core/services/structure_service.py`, `core/domain/entities.py`.

---

## 1. Why this matters

A geological plane (bedding, foliation, fault, joint) is oriented in 3D, but most
measurements are recorded on a **horizontal compass + vertical inclinometer**. The
same plane can be written in several notations, and a plane has **two** horizontal
strike directions 180° apart, which is the root of almost every conversion bug.

The four mainstream notations for a plane are:

| Notation | Example | Encodes |
| :--- | :--- | :--- |
| **Azimuth strike/dip** | `045/25SE` | strike azimuth + dip + dip-direction **label** |
| **Quadrant strike/dip** | `N45E/25SE` | strike as N/S ± angle ± E/W + dip |
| **Right-hand rule (RHR)** | `045/25` | strike azimuth + dip; dip is 90° right of strike |
| **Dip / dip direction** | `25/135` | dip angle + dip-direction azimuth |

Authoritative machine vocabularies (CGI / GeoSciML) recognise exactly two
machine-friendly forms — `dip dip direction` and `strike dip right hand rule` —
see the [CGI Convention Code vocabulary](http://geosciml.org/resource/vocabulary/cgi/current/conventioncode.rdf).

> A clear, self-contained treatment of the four conventions, their formulas and
> the "right-hand rule" appears in Nkodia (2026),
> [*Why Strike and Dip Conversions Confuse Even Professional Geologists?*](https://blogs.egu.eu/divisions/ts/2026/01/16/strike-and-dip-conversion-ai/),
> EGU Tectonics and Structural Geology blog. It is the primary reference for
> §2–§4 below.

---

## 2. Definitions (planar)

Let:

- **α (strike azimuth)** = azimuth of the horizontal line of intersection between
  the plane and a horizontal surface, measured clockwise from North, 0–360°.
- **δ (dip)** = maximum inclination of the plane, 0–90°, measured in a **vertical
  plane perpendicular to strike**.
- **β (dip direction)** = azimuth of the line of steepest descent, 0–360°.

Two geometric invariants:

1. **β ⟂ α**: the dip direction is always 90° from the strike.
2. For a given strike azimuth α there are exactly two valid dip directions:
   **α + 90°** and **α − 90°**. A dip-direction **label** (NE/SE/SW/NW) or the
   right-hand rule selects which one.

Strike has a **180° ambiguity** unless the right-hand rule is applied: `α` and
`α + 180°` are the same line. RHR resolves it by *defining*:

```
β = (α_RHR + 90°) mod 360°
```

Equivalently:

```
α_RHR = (β − 90°) mod 360°
```

---

## 3. Conversion matrix

### 3.1 Quadrant strike → azimuth

| Quadrant | Azimuth α |
| :--- | :--- |
| `N θ E` | `θ` |
| `S θ E` | `180 − θ` |
| `S θ W` | `180 + θ` |
| `N θ W` | `360 − θ`  (→ `000` when 360) |

Example: `N 15° W` → `360 − 15 = 345`.

### 3.2 Azimuth strike → dip direction (label disambiguates)

```
β ∈ { (α + 90) mod 360, (α − 90) mod 360 }
```

Pick the candidate whose quadrant matches the recorded dip-direction label.

Example: α = `345` (N15W). Candidates: `345+90 = 435 → 75` (NE) and
`345−90 = 255` (SW). A record `22° SW` therefore means **β = 255**, not 225.

### 3.3 Dip direction → RHR strike

```
α_RHR = (β − 90°) mod 360°
```

Example: β = 255 → α_RHR = 165 (i.e. `S15E`).

> **Key nuance**: a *measured* strike `N15W (345)` dipping `SW` is **not** the
> RHR strike. Its RHR-equivalent is `S15E (165)`. RHR is a *choice* of strike,
> not a property of the plane. Any pipeline that hands strike to stereonet
> software must say which one it is exporting.

### 3.4 Full chain (worked example from the sample data) — **canonical case**

> **Confirmed by the user (2026-12-08)** and registered as the reference fixture for
> Phase A unit tests: `N15W/22SW → (strike 345, dip 22, dip_dir 255)`.

Given `RUMBO = N 15° W`, `ECHADO = 22° SW`:

| Step | Result |
| :--- | :--- |
| Quadrant → strike azimuth | 345 |
| Dip (text) | 22 |
| Dip-direction candidates | 75 (NE) or 255 (SW) |
| Label `SW` selects | **β = 255** |
| RHR strike | `(255 − 90) mod 360 = 165` (`S15E`) |
| Dip/dip direction | `22 / 255` |

Cross-check of the equivalent notations for this one plane:

| Convention | Value |
| :--- | :--- |
| Quadrant | `N15W / 22SW` |
| Dip / dip direction | `22 / 255` |
| RHR strike / dip | `165 / 22` |

---

## 4. The "cardinal centre" pitfall

A dip-direction **label** (`SW`, `NE`, …) is a *quadrant*, not a precise azimuth.
Mapping the label directly to its compass centre —

- `SW → 225`, `NE → 45`, `SE → 135`, `NW → 315`

— is **wrong** when the label is attached to a strike, because the dip direction
must be **exactly perpendicular** to that strike, not the quadrant centre.

Consequence for SecInterp: `parse_dip("22 SW")` returns `(22.0, 225.0)`. The
`225.0` is the **cardinal centre**, not the correct dip direction `255` for
`strike = 345`. The correct procedure is:

1. Parse strike → azimuth α.
2. Parse dip angle δ (text authoritative).
3. Use the label **only** to choose the ±90 side and compute
   `β = α ∓ 90`.

This is already the rule recorded in `implementation_plan_interop_stereonet_3d.md`
§3/§8; the research confirms it against the standard geometry.

---

## 5. Apparent dip

The apparent dip δ′ in a vertical cross-section whose azimuth is A is the standard
trigonometric relation:

```
tan(δ′) = tan(δ) · sin(A − α)
```

where α is the strike azimuth and A is the section azimuth.

- When the section is perpendicular to strike (`A = α ± 90`), `sin(±90) = ±1` →
  `δ′ = ±δ` (true dip magnitude).
- When the section is parallel to strike (`A = α`), `sin(0) = 0` → `δ′ = 0`.

The **sign** of δ′ records the direction of plunge relative to the section's
directed azimuth: positive dips toward the section end, negative toward its start.
SecInterp's `calculate_apparent_dip` returns this **signed** value
(`tan⁻¹(tan δ · sin(α − A))`), which is the same magnitude as the standard form
with the sign convention flipped — fine for section plotting, but the sign
convention must be pinned in the parser and tests. See also the USGS apparent-dip
calculator [USGS TM 7-C28](https://pubs.usgs.gov/tm/07/c28/tm7c28.XML).

---

## 6. Lineations (trend/plunge, rake/pitch) — related, out of scope

The same data model family covers **lines** (slickenlines, lineations, fold axes):

- **Trend** = azimuth of the horizontal projection of the line (0–360°).
- **Plunge** = vertical angle between the line and horizontal (0–90°).
- **Rake/pitch** = angle between the line and the **strike** of the plane that
  contains it, measured **within** the plane (0–90°).

Standard relation between a line's rake r (measured from strike) in a plane of dip
δ and its plunge p:

```
sin(p) = sin(r) · sin(δ)
```

Fault **rake** and slickenline kinematics are explicitly out of scope for
SecInterp Phase A (plan §2/§7); they are listed here only to draw the boundary and
to prevent a future parser from silently mixing plane and line conventions.

---

## 7. SecInterp audit against these fundamentals

### 7.1 Code map

| Concern | Location |
| :--- | :--- |
| Quadrant/azimuth strike parse | `../../core/utils/parsing.py` — `parse_strike`, `_parse_quadrant_strike` |
| Dip parse + cardinal centre | `../../core/utils/parsing.py` — `parse_dip`, `cardinal_to_azimuth` |
| Apparent dip (signed) | `../../core/utils/geology.py` — `calculate_apparent_dip` |
| Section azimuth | `../../core/utils/spatial.py` — `calculate_line_azimuth` |
| Parse + project | `../../core/services/structure_service.py` — `_parse_structural_data` |
| Measurement DTO | `../../core/domain/entities.py` — `StructureMeasurement` |

### 7.2 Findings

1. **`parse_strike` quadrant conversion is correct** (`N E→θ`, `N W→360−θ`,
   `S E→180−θ`, `S W→180+θ`) and wraps to 0–360. ✓
2. **`parse_strike` is encoding-fragile.** It strips `°`, `º`, `ø` and `O`, but a
   Latin-1 `°` misread as UTF-8 yields `U+FFFD` (mojibake) and the function can
   silently return the bare angle (`N 15° W → 15` instead of `345`). The sample
   `basedatosestruct.csv` is Latin-1; `basedatosestruct_clean.csv` is UTF-8 but has
   the degree sign double-mangled (`M-BM-` sequences). The importer must pin the
   encoding and `parse_strike` should refuse a quadrant that lost its E/W.
3. **`parse_dip` returns the cardinal centre for the direction** (`SW → 225`),
   which is **not** the dip direction when a strike is present. It must be used
   only to disambiguate the ±90 side; `β` must be derived from strike. ✗ (for
   export; fine for display-only "SW" labels)
4. **`calculate_apparent_dip` is signed** and its magnitude matches
   `tan δ′ = tan δ · sin(angle)`. The sign convention (relative to section start)
   is not documented in code or tests. ⚠
5. **`calculate_line_azimuth` is correct** — `atan2(east, north)` → compass
   bearing 0–360°. ✓
6. **`StructureMeasurement` stores `original_strike` + `original_dip` only**; it
   has **no `dip_dir`** and no source `(x, y)`. Phase A requires adding
   `dip_dir` (and `source_point` for 3D/Phase B). ⚠ (already in the plan)
7. **Sample data conflict**: numeric `DIP = 45` vs text `ECHADO = 22`. The plan
   already decides the **text dip is authoritative**; the numeric column should be
   treated as suspect / overridden, and this must be logged.

### 7.3 Recommendations for Phase A

1. Add `dip_dir: float | None` and `source_point: tuple[float, float] | None` to
   `StructureMeasurement`.
2. In `structure_service`, after parsing `strike` and `dip`, compute `dip_dir`
   from the label side: `dip_dir = (strike ± 90) mod 360`, choosing the candidate
   whose quadrant contains the recorded label. Never reuse `parse_dip`'s cardinal
   centre for the export.
3. Export `dip_dir` + `dip` as the primary pair, `strike` as auxiliary, and make
   explicit whether `strike` is the **measured** strike or the **RHR** strike
   (recommendation: export measured strike + dip direction; stereonet plugins that
   want RHR can derive it).
4. Hardened encoding + a unit test table that maps
   `NθE / SθE / SθW / NθW` → azimuth and `strike+dip label → dip_dir`, including
   the sample's `N15W / 22SW → (strike 345, dip 22, dip_dir 255)`.
5. Document the signed apparent-dip convention and add boundary tests
   (`A = α ± 90 → ±δ`, `A = α → 0`).

---

## 8. References

- Nkodia, H. (2026-01-16). *Why Strike and Dip Conversions Confuse Even
  Professional Geologists?* EGU Tectonics and Structural Geology blog.
  <https://blogs.egu.eu/divisions/ts/2026/01/16/strike-and-dip-conversion-ai/>
- CGI Geoscience Terminology Working Group. *Convention Code for Strike and Dip
  Measurements* (SKOS-RDF). `dip dip direction`, `strike dip right hand rule`.
  <http://geosciml.org/resource/vocabulary/cgi/current/conventioncode.rdf>
- Allmendinger, R. W. *Modern structural practice: a structural geology laboratory
  manual for the 21st century* (Stereonet). <https://www.rickallmendinger.net/>
- Marshak, S. & Mitra, G. (1988). *Basic Methods of Structural Geology*. Pearson.
- Ragan, D. M. (2009). *Structural Geology: An Introduction to Geometrical
  Techniques*. Cambridge University Press.
- USGS *Techniques and Methods 7-C28 — Apparent dip calculator for spreadsheets*.
  <https://pubs.usgs.gov/tm/07/c28/tm7c28.XML>
