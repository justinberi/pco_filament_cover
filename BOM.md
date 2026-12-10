# Bill of materials (v2)

One cover. Prices vary by region and change often, so none are listed: check the linked vendor.
A machine-readable copy is in [`bom.csv`](bom.csv). Derived sizes come from
[`design/derived_dimensions.json`](design/derived_dimensions.json).

## Purchased parts

| # | Part | Spec | Qty | Example sources | Notes |
|---|------|------|-----|-----------------|-------|
| 1 | Clear cast acrylic (Perspex) window | 3 mm cast PMMA, **260 × 300 mm**, square corners, sawn edges are fine because they're hidden | 1 | [Cut My (UK)](https://cutmy.co.uk/plastic/acrylic-perspex-sheets/clear) · [TAP Plastics (US)](https://tapplastics.com/acrylic_sheets_cast_clear) · [Acme Plastics (US)](https://acmeplastics.com/cut-to-size-clear-acrylic-sheet-cast) | Sits in a groove behind the 9 mm PETG rim, so its edge never shows. The ±1 mm cut tolerance is covered: +1 mm still clears the groove bottom, and a −1 mm window pushed to one side is still held 2 mm inside the band. 3 mm cast sheet varies in thickness, so the groove is 3.6 mm wide. |
| 2 | Neodymium block magnets | **10 × 2 × 2 mm, N52**, magnetised through a 2 mm side, Ni-Cu-Ni | 36: 32 in the walls + 4 for the basket (buy 50 to cover the split-tkl keyboard's 6 and spares) | Generic listings on AliExpress, Amazon and eBay: search "10x2x2mm N52 block magnet". No verified listing found yet. | **Same part as the split-tkl keyboard.** The keyboard session confirmed the size and grade but hasn't picked a supplier. Check the listing says *block* (not disc) and *magnetised through thickness*. No vendor publishes pull data for this size; by comparison, [supermagnete Q-10-04-02-N](https://www.supermagnete.de/eng/block-magnets-neodymium/block-magnet-10mm-4mm-2mm_Q-10-04-02-N) (10 × 4 × 2 mm) is rated about 1.1 kg, so ≈0.55 kg is assumed for 10 × 2 × 2 mm. Mark the pole faces on the stack before fitting. |
| 3 | Clear two-part epoxy | Structural, solventless, ~30 min pot life, e.g. **Loctite EA E-30CL** | ~30 ml | [McMaster-Carr (E-30CL)](https://www.mcmaster.com/loctite-e-30cl) · [Henkel data](https://www.henkel-adhesives.com/us/en/product/structural-adhesives/loctite_ea_e-30cl.html) | Bonds the magnets, the window (small dabs at the lip corner) and the four seams (whole face). Allow 24 h cure at 22 °C. Avoid solvent cements, which craze acrylic. |
| 4 | Silica gel desiccant packs | 10 g, orange-indicating (orange → green when spent), rechargeable | 8–10 | [Dry & Dry 10 g ×50](https://www.walmart.com/ip/10-Gram-50-Packs-Dry-Dry-Food-Safe-Orange-Indicating-Orange-to-Dark-Green-Mixed-Silica-Gel-Packets-FDA-Compliant/119952149) · [wisedry 20 g rechargeable](https://www.walmart.com/ip/wisedry-20-Gram-12-Packs-Rechargeable-Silica-Gel-Packets-Microwave-Fast-Reactivate-2MINS-Moisture-Absorber-Desiccant-Packs-Orange-Indicating-Beads-Fo/2092689921) | The basket's inside is about 177 × 57 × 26 mm (≈260 cm³). |
| 5 | PETG filament | 1.75 mm, any colour | ≈0.8 kg | [Prusament PETG](https://www.prusa3d.com/product/prusament-petg-jet-black-1kg/) | The estimate is about 760 g including infill, brims and coupons, so one 1 kg spool is enough. |

## Optional

| # | Part | Spec | Qty | Notes |
|---|------|------|-----|-------|
| 6 | Thin closed-cell foam or felt tape | 4–5 mm wide, ≤1 mm thick | ~1.2 m | Only if the wall end doesn't seal well on the steel. It costs magnet pull, so test on a coupon first. |

## Consumables

240-grit sandpaper (scuff the acrylic edge strip and the bond faces; lap the contact face), isopropyl alcohol, masking tape, nitrile gloves, mixing cups and sticks, a paint pen (mark magnet pole faces), release film (baking paper), a 2.6 mm spacer sheet smaller than 248 × 288, and a 300 mm carbon-steel bar or ruler to set the magnets flush.

## Printed parts (PETG)

| Part | Qty | Print notes |
|------|-----|-------------|
| Corner TL (finger pull, tongue on one end, groove on the other) | 1 | front face down, no supports |
| Corner TR (finger pull) | 1 | mirror of TL |
| Corner BL (one basket rail with its end stop and stop-magnet pocket) | 1 | front face down |
| Corner BR (the other rail, stop and magnet pocket) | 1 | mirror of BL |
| Desiccant basket 180 × 60 × 32 (2 magnet pockets in the front face, 1.5 mm deep) | 1 | open top up |
| Magnet test coupons (36 mm wall stub, 2 slots) | 4 | print first, test pull **and** sliding on the printer |

**Not used:** screws, bolts, heat-set inserts, clips, flange. Only magnets, printed parts and epoxy, all bonded out of sight.
