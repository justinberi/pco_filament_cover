# Prusa CORE One — magnetic spool cover

A removable, fastener-free cover for the filament spool on the side of a **Prusa CORE One**.
Printed **PETG** walls hold to the printer's steel side with **neodymium magnets**. A clear
**cast acrylic (Perspex) window** is **epoxied** into the frame, and a **desiccant basket** sits on
the floor. To change filament, grab the **finger pulls** and pull the whole cover off.

![Concept pictorial](docs/concepts/01-concept-pictorial.svg)

> **Status: concept.** The drawings and BOM are done. The CAD model will be built in SolidCraft once
> the printer measurements in [design notes](docs/design-notes.md#assumptions-to-verify-on-the-printer-blocking-cad-freeze) are taken.

## At a glance

| | |
|---|---|
| Outside | 302 × 342 × 106 mm |
| Inside | 260 × 300 × 100 mm (fits a 1 kg spool, Ø200 × 70) |
| Window | 3 mm cast acrylic, 258 × 298 mm, flush in the rim |
| Retention | 16 × Ø10×3 N52 magnets, ≈11 kgf estimated pull-off |
| Desiccant | removable 180 × 60 × 32 mm basket, 8–10 × 10 g packs |
| Printing | 4 corner parts + basket + splices, 3 plates, no supports, ≈0.94 kg PETG |
| Fasteners | none |

## Drawings

| | |
|---|---|
| [01 Pictorial](docs/concepts/01-concept-pictorial.svg) | Overall concept |
| [02 Orthographic](docs/concepts/02-orthographic.svg) | Front, side, top, sections A-A / B-B with dimensions |
| [03 Details](docs/concepts/03-construction-details.svg) | Magnet pocket, window bond, finger pull, basket rails, seam joint |
| [04 Print plan](docs/concepts/04-print-plan.svg) | Plate layouts for the 250 × 220 bed |
| [05 Installed](docs/concepts/05-installed.svg) | On the printer, plus the measurement checklist |

## Repo layout

```
design/parameters.json   driving dimensions (single source of truth)
tools/gen_concepts.py    regenerates every SVG from the parameters
docs/concepts/           SVG concept drawings
docs/design-notes.md     requirements, rationale, assumptions, assembly, risks
BOM.md, bom.csv          purchased parts with sources
cad/                     CAD model (pending)
```

Edit `design/parameters.json`, then run `python3 tools/gen_concepts.py` (standard library only) to redraw.

## Parts

See [BOM.md](BOM.md). In short: one 258 × 298 × 3 mm cast acrylic sheet, 16 Ø10×3 N52 magnets, clear
two-part epoxy, 10 g indicating silica packs, and about 1 kg of PETG.

## License

MIT — see [LICENSE](LICENSE).
