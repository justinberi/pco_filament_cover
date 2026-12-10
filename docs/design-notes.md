# Design notes

## Requirements (from the brief)

1. Encloses the filament spool on the side of a Prusa CORE One.
2. Printed PETG walls that hold to the printer's steel side with **magnets only**: no fasteners.
3. A Perspex (cast acrylic) window **epoxied** into the printed walls.
4. One wall carries a **basket for desiccant packs**.
5. To change filament the **whole cover is pulled off**, so the walls need **finger/hand holds**.

## Concept

A five-sided box with the open side against the printer.

| Element | Choice | Why |
|---|---|---|
| Frame | PETG, 3 mm walls, 18 × 5 mm rear flange, 10 × 3 mm front lip | The flange gives a flat magnet/seal face. The lip gives a 10 mm glue land for the window. |
| Window | 3 mm cast acrylic, 258 × 298, sits **flush inside the rim** on the lip | The rim protects the edges, a 1 mm gap absorbs vendor tolerance, and epoxy fills the gap. |
| Retention | 16 × Ø10×3 N52 magnets in blind pockets open to the **front** of the flange, 0.6 mm PETG skin on the steel side, epoxy cap | Prints without pausing. The skin protects the powder coat. Magnets can be left out to tune pull. |
| Hand holds | Closed finger pockets on both vertical walls, slanted 45° toward the window | The slant is an undercut that hooks the fingers when pulling straight off, and it prints without support. The closed back keeps the box sealed. |
| Desiccant | Removable basket (180 × 60 × 32) on two dovetail rails on the floor | Gravity holds the packs. It slides out from the open printer side for recharging and is trapped by the printer when mounted. Orange-indicating gel is visible through the window. |
| Printability | Four L-shaped corner parts, two per plate, contact face down | The cover (302 × 342) is larger than the 250 × 220 bed. Corners stay monolithic and stiff. |
| Seams | Glued dovetail key in the flange + 2 mm splice plate inside the wall; the window bridges all four seams | No fasteners. The bonded window turns the frame into a stiff box. |

Overall size: **302 × 342 × 106 mm** outside, **260 × 300 × 100 mm** inside.

## Numbers and estimates

- Magnet pull: 16 × 2.3 kg rated × 0.3 derate ≈ **11 kgf** pull-off. The derate covers the 0.6 mm skin, the powder coat and thin sheet steel. Shear (sliding) resistance ≈ 0.3 × 11 ≈ 3–4 kgf against a cover weighing about 1.2 kg, so it won't slide. The pull-off is firm, but the hand holds let you peel from one side. **Test with the coupon.**
- Mass: PETG ≈ 0.85 kg solid-equivalent (≈0.94 kg filament with allowance), acrylic ≈ 0.27 kg, desiccant ≈ 0.1 kg.
- Spool clearance at the default parameters: 27 mm sideways at the finger pulls, 23 mm above the basket, 12 mm in front of the spool face.
- Desiccant volume ≈ 260 cm³, about 8–10 × 10 g packs.

## Assumptions to verify on the printer (blocking CAD freeze)

1. **Flat steel ring:** a 302 × 342 mm area around the spool must be flat steel, free of screws, vents and labels. If not, adjust `interior_*`, `flange_width`, or add local notches.
2. **Spool hub position** (from the front edge and the floor) and the holder arm profile. The cover centre is assumed to be 10 mm below the hub.
3. **Spool protrusion** from the side face with a full 1 kg spool. This drives `interior_depth`, which defaults to 100 mm. Polymaker-width spools (~75 mm) need ≥105 mm.
4. **PTFE inlet / filament sensor:** inside the footprint, or does the cover need a notch?
5. **Steel thickness and coating:** print a magnet coupon, stick it on, and pull it with a luggage scale.
6. **Door and lid clearance** at the front and top edges.

Sources for the printer data: [iFixit CORE One](https://www.ifixit.com/Device/Prusa_CORE_One) (415 × 444 × 555 mm, steel exoskeleton) and the [Prusa CORE One glossary](https://help.prusa3d.com/article/core-one-glossary_980046?product=core-one) (spool holder and PTFE inlet on the side). Community holders such as [Printables 1268245](https://www.printables.com/model/1268245-left-side-panel-filament-mod-for-core-one) note that the side panels aren't symmetrical, so the spool side is fixed.

## Assembly

1. Print the magnet coupons and check the pull on the printer (step 5 above).
2. Print plates 1–3. Lay the corners contact-face-down on a flat reference (glass or a stone counter).
3. Scuff and wipe the bond faces. Epoxy the flange dovetail keys and the splice plates across the four seams. Keep everything flat while it cures.
4. Drop a magnet into each pocket on a dab of epoxy, then top up flush. Polarity doesn't matter.
5. Peel the acrylic's protective film back 12 mm from the edges only. Scuff that strip with 240 grit and wipe it with IPA. Mask the aperture. Run a bead of epoxy on the lip, lay the window in, fill the edge gap, weight it, and cure 24 h.
6. Fill the basket with packs and slide it onto the rails.
7. Offer the cover up to the printer: it self-locates by eye and snaps on.

## Risks

| Risk | Mitigation |
|---|---|
| Pull too weak or too strong | Coupon test. Leave out magnets, or add a second ring in v2. |
| Epoxy crazing the acrylic | Use cast acrylic and a solventless 2-part epoxy. Test on an offcut. |
| Frame bows over the 300 mm spans before the window is bonded | Glue on a flat reference. The bonded window stiffens the box. |
| Desiccant saturates fast because the seal leaks | Optional thin foam tape on the flange. Indicating gel shows when to recharge. |
| Cover too big for the flat steel area | Measurement step 1 before CAD freeze. Everything is parametric. |
