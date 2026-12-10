# Prusa CORE One — magnetic spool cover

A removable, fastener-free cover for the filament spool on the side of a **Prusa CORE One**.
Plain, flangeless printed **PETG** walls hold to the printer's steel side with **32 small bar magnets**
glued into slots in the wall ends. A clear **cast acrylic (Perspex) window** is slotted in behind an opaque rim,
held by a 45° wedge and small hidden glue dabs, so no glue shows from outside. A **desiccant basket** sits on the floor. To change
filament, grab the **finger pulls** and pull the whole cover off.

![Concept pictorial](docs/concepts/01-concept-pictorial.svg)

> **Status: concept.** The drawings and BOM are done. The CAD model will be built in SolidCraft once
> the printer measurements in [design notes](docs/design-notes.md#assumptions-to-verify-on-the-printer-blocking-cad-freeze) are taken.

## At a glance

| | |
|---|---|
| Outside | 266 × 306 × 106.6 mm, no flange |
| Inside | 260 × 300 × 100 mm (fits a 1 kg spool, Ø200 × 70) |
| Window | 3 mm cast acrylic, 260 × 300 mm, edges hidden in a groove behind a 9 mm rim |
| Retention | 32 × 10×2×2 mm N52 bar magnets (same part as the split-tkl keyboard), ≈8.8 kgf estimated pull-off |
| Desiccant | removable 180 × 60 × 32 mm basket, 8–10 × 10 g packs |
| Printing | 4 corner parts + basket, front face down, no supports (checked by a layer scan), ≈0.76 kg PETG |
| Fasteners | none |

## Drawings

| | |
|---|---|
| [01 Pictorial](docs/concepts/01-concept-pictorial.svg) | Overall concept |
| [02 Orthographic](docs/concepts/02-orthographic.svg) | Front, rear (magnet slots), top, sections A-A / B-B with dimensions |
| [03 Details](docs/concepts/03-construction-details.svg) | Magnet slot, hidden window groove, finger pull, basket rails, seam joint |
| [04 Print plan](docs/concepts/04-print-plan.svg) | Plate layouts for the 250 × 220 bed |
| [05 Installed](docs/concepts/05-installed.svg) | On the printer, plus the measurement checklist |

## Repo layout

```
design/parameters.json   driving dimensions (single source of truth)
design/derived_dimensions.json  every derived size + 53 fit, visibility and printability checks
tools/gen_concepts.py    regenerates every SVG and re-runs the checks
docs/concepts/           SVG concept drawings
docs/design-notes.md     requirements, rationale, assumptions, assembly, risks
BOM.md, bom.csv          purchased parts with sources
cad/                     CAD model (pending)
```

Edit `design/parameters.json`, then run `python3 tools/gen_concepts.py` (standard library only) to redraw. It exits non-zero if any fit, glue-visibility or printability check fails.

## Parts

See [BOM.md](BOM.md). In short: one 260 × 300 × 3 mm cast acrylic sheet, 36 (+spares) 10×2×2 N52 bar magnets, clear
two-part epoxy, 10 g indicating silica packs, and about 0.8 kg of PETG.

## License

MIT — see [LICENSE](LICENSE).
