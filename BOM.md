# Bill of materials

One cover. Prices vary by region and change often, so none are listed: check the linked vendor.
A machine-readable copy is in [`bom.csv`](bom.csv).

## Purchased parts

| # | Part | Spec | Qty | Example sources | Notes |
|---|------|------|-----|-----------------|-------|
| 1 | Clear cast acrylic (Perspex) window | 3 mm cast PMMA, **258 × 298 mm**, square corners, edges sawn or polished | 1 | [Cut My (UK)](https://cutmy.co.uk/plastic/acrylic-perspex-sheets/clear) · [TAP Plastics (US)](https://tapplastics.com/acrylic_sheets_cast_clear) · [Acme Plastics (US)](https://acmeplastics.com/cut-to-size-clear-acrylic-sheet-cast) | Vendors quote ±1 mm. The size is 2 mm under the 260 × 300 opening, so an oversize sheet still fits. Cast is clearer and less prone to crazing near epoxy than extruded. Cut-to-size orders are usually non-returnable. |
| 2 | Neodymium disc magnets | Ø10 × 3 mm, **N52**, axial, Ni-plated | 16 (+4 spare) | [supermagnete S-10-03-N52N](https://www.supermagnete.de/eng/disc-magnets-neodymium/disc-magnet-10mm-3mm_S-10-03-N52N) · [McMaster-Carr N52](https://www.mcmaster.com/products/magnets/magnet-grade~n52/) | Rated ≈2.3 kg each on thick steel. Through the 0.6 mm skin onto painted sheet steel, expect roughly a third of that: ≈11 kgf total. Confirm with the test coupon. Polarity doesn't matter. |
| 3 | Clear two-part epoxy | Structural, optically clear, ~30 min pot life, e.g. **Loctite EA E-30CL** | ~25 ml | [McMaster-Carr (E-30CL)](https://www.mcmaster.com/loctite-e-30cl) · [Henkel data](https://www.henkel-adhesives.com/us/en/product/structural-adhesives/loctite_ea_e-30cl.html) | Bonds the window, the magnets and the seams. Full cure takes 24 h at 22 °C. Any clear 2-part epoxy works; avoid solvent cements (they craze acrylic) and E6000. |
| 4 | Silica gel desiccant packs | 10 g, orange-indicating (orange → green when spent), rechargeable | 8–10 | [Dry & Dry 10 g ×50](https://www.walmart.com/ip/10-Gram-50-Packs-Dry-Dry-Food-Safe-Orange-Indicating-Orange-to-Dark-Green-Mixed-Silica-Gel-Packets-FDA-Compliant/119952149) · [wisedry 20 g rechargeable](https://www.walmart.com/ip/wisedry-20-Gram-12-Packs-Rechargeable-Silica-Gel-Packets-Microwave-Fast-Reactivate-2MINS-Moisture-Absorber-Desiccant-Packs-Orange-Indicating-Beads-Fo/2092689921) | The basket's inside is about 177 × 57 × 26 mm. Indicating gel is visible through the window. |
| 5 | PETG filament | 1.75 mm, any colour | ≈0.95 kg | [Prusament PETG](https://www.prusa3d.com/product/prusament-petg-jet-black-1kg/) | The estimate is about 0.94 kg including infill and brims. One 1 kg spool has little margin, so buy two if you expect reprints. |

## Optional

| # | Part | Spec | Qty | Example sources | Notes |
|---|------|------|-----|-----------------|-------|
| 6 | Closed-cell foam seal tape | 12–15 mm wide, **1–1.5 mm** thick, self-adhesive (EPDM/neoprene) | ~1.3 m | [Polymax 12 × 3 mm](https://www.polymax.co.uk/foam-strip-12mm-x-3mm-x-10m) · [RS PRO 15 × 3 mm](https://au.rs-online.com/web/p/foam-tapes/6191758) | Applied to the flange contact face, it seals better and protects the powder coat, but costs magnet pull (≈30–40 % at 1 mm). Test on the coupon first. The 3 mm tapes listed are only a fallback. |
| 7 | Spare magnets | as #2 | 4 | as #2 | If the coupon test shows too little pull, add a second magnet ring in v2. |

## Consumables

240-grit sandpaper (scuff the acrylic bond strip and printed bond faces), isopropyl alcohol, masking tape, nitrile gloves, mixing cups/sticks.

## Printed parts (PETG)

| Part | Qty | Print notes |
|------|-----|-------------|
| Corner TL (finger pull) | 1 | contact face down, no supports |
| Corner TR (finger pull) | 1 | mirror of TL |
| Corner BL (basket rail) | 1 | contact face down |
| Corner BR (basket rail) | 1 | mirror of BL |
| Desiccant basket 180 × 60 × 32 | 1 | open top up |
| Splice plates 40 × 80 × 2 | 4 | flat |
| Magnet test coupons | 4 | print first, test on the printer |

**Not used:** screws, bolts, heat-set inserts, clips. Only magnets, printed parts and epoxy.
