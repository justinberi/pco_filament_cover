# CAD

The SolidCraft model is **generated**: `tools/build_cad.py` turns `design/parameters.json` into a command
script (`cad/build/cover.json`), and `tools/make_cad.sh` runs it headless and writes everything here:

| File | What |
|------|------|
| `pco_filament_cover.sc` | SolidCraft assembly: Cover (grounded), Basket assembly on the `Basket slide` joint, Test pieces |
| `pco_filament_cover.step` | every body, for other CAD tools |
| `stl/*.stl` | print files, each laid on its print face (front face down for the corners) |
| `bom_from_model.csv` | part list generated from the model's component metadata |
| `model_checks.json`, `model_checks_summary.json` | joints, interference, slide sweep, materials, volume checks |
| `stl_checks.json` | watertight, bed fit, overhang area per STL |
| `renders/` | views used in the README and the review guide |
| `pco_filament_cover_REVIEW.md` | review guide |

Change the design in `design/parameters.json`, then run `tools/make_cad.sh`. Edits made in the SolidCraft
app are lost on the next rebuild.
