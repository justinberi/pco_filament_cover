# Design notes (v2)

## Requirements (from the brief and review)

1. Encloses the filament spool on the side of a Prusa CORE One.
2. Printed PETG walls that hold to the printer's steel side with **magnets only**: no fasteners.
3. A Perspex (cast acrylic) window **epoxied** into the printed walls, **slotted in so no glue can be seen from outside**.
4. One wall carries a **basket for desiccant packs**.
5. To change filament the **whole cover is pulled off**, so the walls need **finger/hand holds**.
6. **No flange**: the magnets are glued into slots in the walls.
7. Magnets: **10 × 2 × 2 mm N52 blocks**, the same part as the split-tkl keyboard, so one order covers both.
8. Review the design three times: done (see [Review log](#review-log)). Review 3's findings are fixed below, but no fourth reviewer has checked those fixes.

## v1 → v2 changes

| v1 | v2 | Why |
|---|---|---|
| 18 × 5 mm rear flange with Ø10×3 disc magnets | No flange; 32 × 10×2×2 bar magnets glued into slots in the wall end face | The flange looked messy and isn't needed |
| Window glued on a lip, flush inside the rim | Window captured in a groove behind a 9 mm opaque rim | No glue visible from outside |
| Printed contact-face down | Printed **front face down** | The visible face gets the smooth sheet finish |
| Flange dovetail key + splice plates | Tongue-and-groove across the wall; the captured window ties the seams | No flange left to key into |

## Concept

A five-sided box, open toward the printer. The outside is plain, flangeless 3 mm walls with a 9 mm front rim. All thickening is on the inside.

| Element | Choice | Why |
|---|---|---|
| Walls | PETG, 3 mm plain wall | Light, stiff with the window bonded in |
| Rear band | 4.6 × 3.7 mm inside thickening at the wall end, 45° step | Gives each 10.2 × 2.2 × 2.1 mm magnet slot 1.2 mm of wall each side and a 1.6 mm floor. Invisible from outside. |
| Magnets | 32 × 10×2×2 N52, marked pole face (10 × 2) to the steel, set **flush** by curing against a steel plate | 8 per wall, 5.7 mm clear of the seam tongue and 12.3 mm clear of the corners. A 2 × 2 bar can't turn in a 2.2 × 2.2 slot, so orientation is fixed when it goes in. |
| Front band and groove | 7 mm inside thickening over the front 13 mm; groove 3.6 wide, bottom 2 mm from the outside; 45° roof that **grows from the outer skin** | Captures the 3 mm window. Printed face-down, every layer of the roof sits on the one below. An undersize window shifted hard to one side still has its far edge 2 mm inside the band, so it can't drop out. |
| Front rim | 3 mm lip reaching 9 mm in from the outside, with a 0.6 × 0.4 mm capillary-break channel in its back face at 6 mm | Hides the window edge and all glue. The channel stops epoxy wicking between the lip and the window toward the aperture. |
| Window | 260 × 300 × 3 mm cast acrylic, 1 mm edge gap, **held between the lip and a 45° wedge** | Not a closed groove: the back is the sloping roof. The smallest window overlaps the band throat by 3.5 mm per side, so it can't fall in. It can rattle up to 1.6 mm (3.6 mm at a shifted far edge) until the glue dabs set. A +1 mm window still fits; a 3.3 mm sheet fits the corner with 0.3 mm to spare. |
| Hand holds | Closed finger pockets on both side walls, slanted 45° toward the window | Undercut hook and sealed back. The inside bump's bed-side face slopes away from the wall, so it grows out of the wall when printed face-down. |
| Desiccant | Removable 180 × 60 × 32 mm basket on two floor dovetail rails. Each rail has a 45°-chamfered end stop holding a magnet; a matching magnet sits in the basket's front face | The slot ceiling rests on the rail top, setting the height, so the basket clears the band step by 0.6 mm. The flanks have 0.2 mm clearance and 0.8 mm undercut. Stop magnets pull 4.0 N (estimated; 2.2× the basket's weight) along the slide, so it stays put even open-side-down, and comes out by hand at about 0.4 kgf. |
| Printability | 4 L-shaped corners (137 × 157 × 106.6 mm), two per plate, front face down | The cover (266 × 306) is larger than the 250 × 220 bed. Every down-facing face is ≥45°, which a layer scan in the generator checks (see below). |
| Filament path | Optional 14 × 8 mm notch in the top wall end at x = 63, between magnets (`ptfe_notch` in the parameters, off by default) | Only needed if the PTFE inlet is inside the footprint (measurement 4) |
| Seams | Glued tongue-and-groove (1.2 × 4 mm); the tongue runs from the contact face to 1 mm short of the groove | The whole seam face is glued, so no dry crack runs from the window to the front; wipe squeeze-out before it cures. The tongue stops short so it doesn't break through the 2 mm skin behind the window. |

**Overall size:** 266 × 306 × 106.6 mm outside, 260 × 300 × 100 mm inside (steel face to the back of the window), 248 × 288 mm clear aperture.

## Dimension checks

`tools/gen_concepts.py` runs **53 assertions** every time it draws and exits non-zero if any fails. All pass at the current parameters. The full list with values is in [`design/derived_dimensions.json`](../design/derived_dimensions.json). Highlights:

| Check | Value | Rule |
|---|---|---|
| Window +1 mm: total gap between groove bottoms | 1.0 mm | ≥ 0.5 |
| Window −1 mm, shifted to one side: far edge inside the band | 2.0 mm | ≥ 2.0 |
| Smallest window can't fall inward past the band | 3.5 mm per side | ≥ 2.0 |
| Glue on the window back face, hidden at a 45° view (refraction, worst-case edge and thickness) | 1.22 mm margin | ≥ 0.5 |
| Dab squeeze-out on the roof corner, hidden at 45° | 1.32 mm margin | ≥ 0.5 |
| Capillary break beyond the worst-case window edge / behind the rim | 0.7 / 2.7 mm | ≥ 0.5 / 1.0 |
| Seam tongue stops short of the groove skin | 1.0 mm | ≥ 0.5 |
| Magnet to the seam tongue | 5.7 mm | ≥ 3 |
| Spool to finger-pull bump / basket / window back | 17.1 / 25.8 / 22.6 mm | ≥ 10 |
| Basket over the band step / dovetail undercut / stop engagement | 0.6 / 0.8 / 5.6 mm | ≥ 0.5 / 0.5 / 3 |
| Stop magnets vs basket weight (open side down) / pull-out force | 2.2× / 0.41 kgf | ≥ 1.5× / ≤ 1.0 |
| **Layer scan, front face down**: islands and overhangs beyond 45° in the plain wall, finger-pull section and rail/stop section | 0 islands, 0 overhangs | 0 |
| Corner part on the bed | 165 × 185 mm (with margin) | ≤ 250 × 220 |
| Estimated pull-off | 8.8 kgf | ≥ 6 |
| Sliding resistance / cover mass | 1.64× | ≥ 1.5 |

**Layer scan.** It slices each wall cross-section every 0.2 mm, sampled at 0.02 mm. It flags any region of a layer that has nothing under it, or that reaches past the layer below by more than 45°. Test shelves at 45° and 47° pass; 50° and 60° fail. On the pre-review geometry it flags both faults that review 2 found, so the test is real. The other features (slots, pocket mouths, notch, seam groove) are vertical extrusions of these sections.

**Viewing angle.** At 45° off normal, the rim hides the window back face out to n = 7.4 mm and the roof out to n = 4.4 mm. At 60°, those become 6.9 and 3.4 mm. The roof check assumes glue reaches the roof only by squeezing out of dabs at the groove-bottom corner, as in the assembly steps below. Glue dragged onto the roof further in (n > 4.4) would show, which is why injecting from inside was dropped.

**Pull figures are estimates.** The basket-magnet force comes from a surface-charge model (Br = 1.45 T), and the cover magnet rating is scaled from a vendor's 10 × 4 × 2 mm block. The coupon test is what counts.

## Estimates

- Magnet pull: 32 × 0.55 kg (estimated rating) × 0.5 derate ≈ **8.8 kgf**. The derate covers the glue film, the powder coat and thin sheet steel.
- Sliding resistance is roughly 20 % of pull ≈ 1.8 kgf, against a cover of ≈1.07 kg (1.64×). That margin is the thinnest in the design: a 0.3–0.4 mm effective gap (paint, an uneven face) would cut it toward 1×. So the coupon test must check **sliding** as well as pull-off. If it slips, there's room for 48 magnets (6 per half-wall), or use 10 × 3 × 2 bars.
- Mass: PETG ≈ 667 g on the cover (≈760 g of filament with coupons and allowance), acrylic ≈ 280 g, desiccant ≈ 100 g, magnets ≈ 11 g, epoxy ≈ 15 g: about 1.07 kg in total.

## Assumptions to verify on the printer (blocking CAD freeze)

1. **Flat steel band:** the 266 × 306 mm outline of the 4.6 mm wall end must land on flat steel, clear of screws, vents and labels.
2. **Spool hub position** (from the front edge and the floor). The cover centre is assumed to be 10 mm below the hub.
3. **Spool position in depth:** the back flange is assumed 8 mm off the steel and the front at 78 mm, inside the 100 mm interior.
4. **PTFE inlet / filament sensor:** inside the footprint, or does it need a notch?
5. **Steel thickness and coating:** glue 2 magnets into a coupon, then test pull-off and sliding with a luggage scale.
6. **Door and lid clearance** at the front and top edges.

Sources for the printer data: [iFixit CORE One](https://www.ifixit.com/Device/Prusa_CORE_One) and the [Prusa CORE One glossary](https://help.prusa3d.com/article/core-one-glossary_980046?product=core-one).

## Assembly

**You need:**
- A flat board.
- A **2.6 mm spacer sheet** smaller than the 248 × 288 aperture. It's 0.4 mm thinner than the lip, so the window always lands on the lip, not on the spacer.
- A **300 mm carbon-steel bar or ruler** that a magnet sticks to.
- Release film (baking paper).
- A paint pen.
- 30-minute clear epoxy.

**Steps:**

1. **Coupon test.** Glue 2 magnets into each coupon and cure. On the printer, check pull-off **and** sliding with a luggage scale.
2. **Prepare the window.** Cut the protective film back **8 mm** from the edge on both faces, so no film is trapped behind the lip even with the window shifted. Scuff the bare border with 240 grit and wipe with IPA. Leave the film on the centre.
3. **Dry fit.** Spacer on the board, window on the spacer. Close the four corners around it, lips on the board. Check the seams close, the window sits on all four lips, and the contact face is flat.
4. **Glue the seams and window in one session**, face-down:
   - **Seams:** epoxy on the **whole seam face**, tongue and butt faces alike.
   - **Window:** small dabs (about 3 mm across, every 40 mm) on the **groove-bottom face**, right next to the lip. Keep them at least 15 mm from any seam, and keep the lip face and roof dry. Optionally, mask the roof with tape.
   - **Close and clean:** close the corners around the window and tape the seams. Wipe any seam squeeze-out at the rim and outer face before it cures.
   - Cure 24 h. Face-down, gravity keeps the dabs at the lip corner; the capillary break stops wicking short of the aperture.
5. **Magnets, one wall per session.**
   - **Mark:** stack the magnets and mark each free pole face with the paint pen.
   - **Glue:** for each wall, put a *small* drop of epoxy in each slot (there's only 0.1 mm behind the magnet) and press the magnet in, mark out.
   - **Set flush:** lay release film over the wall end, then lower the steel bar **straight down** onto it. The magnets are already flush, so they only settle against the bar, which holds them flat while they cure.
   - **Release:** after the cure, **slide the bar off sideways** rather than prising it up.
   - That's four sessions, or two with two bars.
6. **Basket magnets.** Stick a stop magnet to a basket magnet and mark both outer faces. Glue each with its mark facing out: flush in each rail stop, and 1.5 mm deep in the basket's front-face pockets, so each pair attracts.
7. Peel the film. If the contact face rocks on a flat surface, lap it on 240-grit paper on glass. Fill the basket and slide it in to the stops.

## Printing notes

- Front face down on a smooth sheet. Add a 0.4–0.6 mm chamfer (or the slicer's elephant-foot compensation) on the outer front edge so the first layer doesn't flare on the visible rim.
- Every down-facing surface is ≥45°: groove roof, rear-band step, front-band taper, finger-pull bump, and the rail stop chamfer (which merges into the band taper). The layer scan checks this, so no supports are needed.
- The contact face is the top layer; iron it if your profile supports it, for the best seal.

## Risks

| Risk | Mitigation |
|---|---|
| Too little sliding resistance (thin steel, gap) | Coupon test for sliding; flush magnets cured against a plate; lap the face; add magnets (room for 48) |
| Too little pull-off | Same; or switch to 10 × 3 × 2 magnets in deeper slots, which the keyboard README also suggests |
| Epoxy visible in the aperture | Small dabs at the lip corner only, placed before closing; film cut back 8 mm; spacer thinner than the lip; capillary break; seams fully glued; checked hidden at 45° |
| Magnet in sideways (poles not to the steel) | Mark pole faces on the stack; the 2 × 2 section can't rotate once in the slot |
| Basket falls out at filament change | End stops with magnet pairs, about 2.2× the basket's weight |
| Filament path blocked | Optional PTFE notch between magnets (measurement 4) |
| Seams open or step | Tongue-and-groove plus the captured window; glue up on a flat surface |
| Cover too big for the flat steel area | Measurement 1; everything is parametric |
| Magnet supplier unknown | Generic 10×2×2 N52 is common. Confirm "block, magnetised through thickness" before ordering 50 for both projects. |

## Review log

1. **Self review.** Fixed a Detail B profile error and drawing overlaps. Added: glue in the groove bottom only, elephant-foot compensation on the visible edge, and a sliding test for the coupon.
2. **Independent review.** Found two critical printability faults. The groove roof and the finger-pull bump each started as a floating island when printed face-down, despite the "no support" labels. Both were redesigned to grow from the wall, and a layer-scan check was added. Other fixes:
   - Flush, marked magnets cured against a steel plate.
   - Capillary break, a two-stage glue-up, and a refraction-aware glue visibility check.
   - Band 6 → 7 mm, so a shifted undersize window is still retained.
   - Magnet spacing measured from the seam tongue, not the seam.
   - Basket end stop and magnet pairs; optional PTFE notch.
   - Three checks that tested the wrong thing were corrected; hard-coded values moved into the parameters.
3. **Independent review (verification).** Confirmed the review-2 fixes to the roof, the bump, the band, the magnet spacing and the notch. Found new problems, all fixed:
   - The window glue-up as written couldn't be done (film trapped behind the lip, no access to inject). Replaced by film cut-back, a thinner spacer, and dabs placed before closing.
   - The roof glue check used the wrong edge for injected glue. Injection dropped; the check now applies to dabs only.
   - Dry seam cracks would carry glue to the front. Seams are now fully glued.
   - The rail and slot were drawn interfering, and nothing set the basket's height. The dovetail is now parametric and the slot ceiling rests on the rail.
   - The layer scan passed overhangs up to 60°. It's tightened and now fails at 50°.
   - Steel-plate step: plate too small, jump-out and removal problems. Now one wall at a time, lowered straight, slid off.
   - "Captured groove" overstated the window's retention. Now described as lip and wedge, with a fall-in check.
   - Basket magnets on the floor were too weak. Moved to the stops, pulling along the slide.
   - Mass allowance and sliding ratio corrected.
   - BOM part assignment and doc numbers fixed.
   - The seam tongue now stops short of the groove skin.
