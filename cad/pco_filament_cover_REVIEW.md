# Prusa CORE One magnetic spool cover (v2): review guide

A fastener-free side cover for the CORE One's spool. It has four glued PETG corner parts, a 3 mm cast acrylic window in a hidden groove, 32 bar magnets in the wall ends, and a desiccant basket on dovetail rails. Revision v2.

The `.sc` file is **generated** by `tools/build_cad.py` from `design/parameters.json`, using the geometry defined in `tools/gen_concepts.py`. That is the same source the concept drawings and the 53 dimension checks use. Edit `parameters.json`, then run `tools/make_cad.sh`. Edits made in the app are lost on the next rebuild.

**Open it:** `cad/pco_filament_cover.sc`. It is saved at the home pose: the cover in its installed position (z = 0 is the steel face, z points out from the printer), with the basket against its stops.

## How it is organised
| Sub-assembly | Moves on | What is in it | Parts |
|---|---|---|---:|
| Cover | grounded | Corner TL, TR, BL, BR; Window; Wall magnet 01–32; Stop magnet L, R | 39 |
| Basket assembly | joint `Basket slide` | Basket; Basket magnet L, R | 3 |
| Test pieces | fixed (in the Cover rigid group) | Magnet test coupon (print 2) | 1 |

Each moving group is one `joint.rigid_group`. Colours:
- **PETG parts:** orange, with the basket in a darker orange.
- **Acrylic:** light blue at 30 % opacity.
- **Magnets:** grey.

Frame of reference:
- **x:** across the printer's depth.
- **y:** up.
- **z:** out from the steel.

## Joints: drive these
| Joint | Type | Joins | Range from home | Notes |
|---|---|---|---|---|
| Basket slide | slider along z | Cover → Basket assembly | −80 … 0 mm | 0 is against the rail stops. At −80 the basket is fully out past the contact face. |

Motion study `Basket out and back`: the basket slides out to −80 and back in, over 40 steps.

## Where the parts came from
- **Manufacturer models:** none. No vendor publishes a model of a 10 × 2 × 2 mm block magnet.
- **Modelled from datasheet dimensions (2 kinds):**
  - The magnets, as plain 10 × 2 × 2 blocks: 36 in the assembly, plus 4 in the coupons that aren't modelled.
  - The acrylic window, as a 260 × 300 × 3 sheet.
- **Modelled for this design:** the four corners, the basket and the coupon.
- **Licences:** nothing third-party is included.

## Materials and mass
- **Materials:**
  - PETG at 1.27 g/cm³.
  - Cast acrylic (PMMA) at 1.19 g/cm³.
  - NdFeB N52 at 7.5 g/cm³.
  - No body is left on `Default`.
- **Mass by group (solid PETG):**
  - Cover: 0.863 kg, which includes the 0.28 kg window and one coupon.
  - Basket assembly: 0.105 kg.
  - PETG parts total: 679 g.

  This matches the concept estimate of 675 g. In use the cover is about 1.07 kg, with 0.1 kg of desiccant and 15 g of epoxy.

## Checks run (`tools/make_cad.sh` runs all of these and stops on a failure)
| Check | Result |
|---|---|
| Dimension checks (`gen_concepts.py`) | 53 / 53 pass |
| Volume of each body vs a hand calculation (`check_model.py`) | Frame: exact (408 823 mm³). Magnet pockets, tongues, grooves, basket, window and magnets: exact. Corners in total: within 0.02 %. |
| Degrees of freedom and joint conflicts | No conflicts, nothing floating; only the basket group moves (1 dof) |
| Joint to both limits | At −80 the basket's front is at z = 0; at 0 it is back at the stops |
| Slide collision sweep (41 poses) | Clear against the whole cover |
| Static interference at home | 0 interferences (43 bodies; contacts only: window on the lip, basket on the rails and stops, seam faces) |
| Materials (Default bodies) | 0 |
| Print faces | Set on all 6 printed bodies |
| STLs (`check_stl.py`) | All watertight, at z = 0, and within the 250 × 220 × 270 bed. No downward surface steeper than 45° except the basket's bridges (two 10.4 mm slot roofs, two 10.2 mm pocket roofs) and the coupon's 5 mm hole. |
| BOM generated from model | `cad/bom_from_model.csv` |

Intended contacts are touching faces only, so no pairs were excluded.

## Decisions made, for your review
- **Corner split.**
  - TL and BR carry tongues on both seams, and TR and BL have grooves on both. Two part types alternate around the ring, so each corner fits only its neighbours.
  - The tongue is 1.2 × 4 mm. The groove is 0.2 mm wider and 0.3 mm deeper and longer. That leaves 0.8 mm of wall either side of the groove in the 3 mm wall.
  - The tongue's end is chamfered at 45°, so it prints face-down without an overhang.
- **Rail stop width:** 14 mm, which is the 10.2 mm magnet pocket plus 1.9 mm of skin each side. The concepts didn't give a width.
- **Basket orientation:** printed on its underside. The dovetail slot roofs then bridge 10.4 mm. That is easier than printing it on its back, which would leave a 177 mm roof.
- **Coupon:** a 36 × 18 mm stub of the 4.6 mm rear band, with 2 magnet pockets 18 mm apart and a 5 mm hole for the luggage-scale hook. Print 2.
- **Edges:** sharp outside edges and corners, as in the concepts. The visible edge relies on the slicer's elephant-foot compensation, not a modelled chamfer.

## Open questions
- **Test print: pending.** Nothing has been printed yet; the owner will test print when time allows. Start with the 2 magnet coupons (pull and sliding on the printer), then one corner to check the rim finish and seam fit.
- **Printer measurements:** the outline depends on the measurements in `docs/design-notes.md` (side face size, spool position, steel coating). Check them before printing the corners.
- **Magnet pull and sliding:** these are estimates until the coupon is tested on the printer. Sliding is the tightest margin, at 1.64×.
- **Groove walls:** a 0.8 mm skin outside the seam groove is about two perimeters. If the seam shows through, widen the wall or move to a 1.0 mm tongue.

## How to change it
- `design/parameters.json` holds every dimension.
- `tools/gen_concepts.py` derives the sections and runs the dimension checks.
- `tools/build_cad.py` builds the model, with the part names, BOM metadata, joints and exports.
- `tools/make_cad.sh` rebuilds everything and runs every check (headless, capped at 10 GB).
