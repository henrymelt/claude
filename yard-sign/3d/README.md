# Re-elect Jeff Renaud: 3D-printable mini yard sign

Made for the **Bambu Lab A1** (256 × 256 × 256 mm build volume).

| File | What it is | Size (mm) |
|---|---|---|
| `sign-navy.stl` | Plate, stakes and raised name | 200 × 210 × 3.6 |
| `sign-white.stl` | White centre panel and white lettering | 200 × 136 × 1.2 (sits on top of the plate) |
| `sign-single-color.stl` | One-filament version: raised text, border and band dividers | 200 × 210 × 4.0 |
| `stand.stl` | Desk stand with slots for the stakes | 130 × 24 × 14 |

The sign prints flat, face up, with no supports.

## Two colours (A1 with AMS lite)
1. In Bambu Studio choose **File → Import**, select **both** `sign-navy.stl` and `sign-white.stl`, and click **Yes** when asked to load them as a single object with multiple parts.
2. Assign navy filament to the navy part and white to the white part.
3. Settings: PLA, 0.4 mm nozzle, 0.12 or 0.16 mm layers for crisp text, 15 % infill, no supports.

## One colour (no AMS)
Print `sign-single-color.stl` (preview: `preview-single-color.png`).
- The plate is 2.4 mm thick. The lettering, border and the two lines marking the bands stand 1.6 mm above it, so the text reads by its shadow.
- Settings: PLA, 0.4 mm nozzle, 0.12 or 0.16 mm layers, 15 % infill, no supports, textured PEI plate.
- A matte filament shows the raised text better than a glossy or silk one.
- Optional: run a paint pen or a light dry-brush of white over the raised letters for a two-tone look.

## Desk stand
Print `stand.stl` on its own and push the stakes into the slots. The pointed stakes can also go straight into a plant pot.

## Notes
- The "Authorized by…" line is small (3.2 mm capitals). Print it with 0.12 mm layers, or delete that line in `make_sign.py` if it comes out soft.
- To change any text or size, edit `make_sign.py` and run `python3 make_sign.py`. It needs `pip install manifold3d trimesh shapely matplotlib numpy`.
