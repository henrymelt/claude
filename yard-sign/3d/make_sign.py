"""Generate a printable miniature 'Re-elect Jeff Renaud' yard sign.

Outputs (mm, Z up, sign lies flat face-up on the bed):
  sign-navy.stl          base plate + stakes + raised name (navy filament)
  sign-white.stl         white panel + white lettering (white filament)
  sign-single-color.stl  one-filament version: raised text, border and dividers
  stand.stl              desk stand with two slots for the stakes
Fits a Bambu Lab A1 (256 x 256 x 256 mm).
"""
import numpy as np
import manifold3d as m3d
import trimesh
from shapely.geometry import Polygon
from shapely.geometry.polygon import orient
from matplotlib.textpath import TextPath
from matplotlib.font_manager import FontProperties

FONT_BLACK = "/usr/share/fonts/opentype/inter/Inter-Black.otf"

W, H = 200.0, 150.0       # sign face
T = 2.4                   # plate thickness
BAND = 35.0               # height of top & bottom navy bands
PANEL_Z = 0.8             # white panel height above plate
TEXT_Z = 1.2              # lettering height above plate
LEG_W, LEG_L, LEG_X = 8.0, 60.0, 40.0   # stakes
TIP = 10.0


def text_cs(s, font, cap_height=None, width=None, cx=0.0, cy=0.0):
    """Text as a CrossSection, centred on (cx, cy), scaled by cap height or width."""
    fp = FontProperties(fname=font)
    geom = Polygon()
    for p in TextPath((0, 0), s, size=100, prop=fp).to_polygons():
        if len(p) > 3:
            geom = geom.symmetric_difference(Polygon(p).buffer(0))  # even-odd fill
    polys = [geom] if geom.geom_type == "Polygon" else list(geom.geoms)
    contours = []
    for poly in polys:
        poly = orient(poly, 1.0)  # exterior CCW, holes CW (manifold's positive rule)
        contours.append(np.asarray(poly.exterior.coords)[:-1])
        contours += [np.asarray(r.coords)[:-1] for r in poly.interiors]
    cs = m3d.CrossSection(contours)
    (x0, y0, x1, y1) = cs.bounds()
    if width is not None:
        k = width / (x1 - x0)
    else:
        k = cap_height / TextPath((0, 0), "H", size=100, prop=fp).get_extents().height
    return cs.translate((-(x0 + x1) / 2, -(y0 + y1) / 2)).scale((k, k)).translate((cx, cy))


def rect(x0, y0, x1, y1):
    return m3d.CrossSection.square((x1 - x0, y1 - y0)).translate((x0, y0))


def extrude(cs, z0, h):
    return cs.extrude(h).translate((0, 0, z0))


# --- navy body: plate + stakes + raised name -------------------------------
plate = rect(0, 0, W, H)
legs = m3d.CrossSection()
for cx in (W / 2 - LEG_X, W / 2 + LEG_X):
    leg = m3d.CrossSection([np.array([
        (cx - LEG_W / 2, 1.0), (cx - LEG_W / 2, -LEG_L + TIP), (cx, -LEG_L),
        (cx + LEG_W / 2, -LEG_L + TIP), (cx + LEG_W / 2, 1.0)])])  # CCW
    legs = legs + leg
navy_base = extrude(plate + legs, 0, T)

panel_y0, panel_y1 = BAND, H - BAND
mid = (panel_y0 + panel_y1) / 2
jeff = text_cs("JEFF", FONT_BLACK, cap_height=20, cx=W / 2, cy=mid + 18)
renaud = text_cs("RENAUD", FONT_BLACK, width=170, cx=W / 2, cy=mid - 14)
name = jeff + renaud
navy = navy_base + extrude(name, T, TEXT_Z)

# --- white body: panel (minus name) + band lettering ------------------------
panel = rect(0, panel_y0, W, panel_y1) - name.offset(0.15, m3d.JoinType.Round)
reelect = text_cs("RE-ELECT", FONT_BLACK, cap_height=15, cx=W / 2, cy=H - BAND / 2)
lasalle = text_cs("LASALLE", FONT_BLACK, cap_height=12, cx=W / 2, cy=BAND / 2)
white = extrude(panel, T, PANEL_Z) + extrude(reelect + lasalle, T, TEXT_Z)

# --- single-colour version: no panel; everything raised so it reads by shadow --
RELIEF = 1.6
BORDER = 3.0
frame = rect(0, 0, W, H) - rect(BORDER, BORDER, W - BORDER, H - BORDER)
dividers = rect(BORDER, panel_y0 - 1, W - BORDER, panel_y0 + 1) + \
    rect(BORDER, panel_y1 - 1, W - BORDER, panel_y1 + 1)
single = navy_base + extrude(frame + dividers + name + reelect + lasalle, T, RELIEF)

# --- desk stand --------------------------------------------------------------
SW, SD, SH = 130.0, 24.0, 14.0
stand = m3d.Manifold.cube((SW, SD, SH)).translate((W / 2 - SW / 2, -LEG_L - 40, 0))
for cx in (W / 2 - LEG_X, W / 2 + LEG_X):
    slot = m3d.Manifold.cube((LEG_W + 0.5, T + 0.4, SH)).translate(
        (cx - (LEG_W + 0.5) / 2, -LEG_L - 40 + SD / 2 - (T + 0.4) / 2, 3.0))
    stand = stand - slot


def save(man, path):
    mesh = man.to_mesh()
    tm = trimesh.Trimesh(vertices=mesh.vert_properties[:, :3], faces=mesh.tri_verts)
    tm.export(path)
    return tm


if __name__ == "__main__":
    import os
    out = os.path.dirname(os.path.abspath(__file__))
    n = save(navy, f"{out}/sign-navy.stl")
    w = save(white, f"{out}/sign-white.stl")
    s = save(single, f"{out}/sign-single-color.stl")
    st = save(stand, f"{out}/stand.stl")
    for label, tm in [("navy", n), ("white", w), ("single", s), ("stand", st)]:
        print(label, "watertight" if tm.is_watertight else "NOT watertight",
              "extents mm:", np.round(tm.extents, 1))

    # Single-colour print plate as 3MF: sign + stand, already laid out for the A1 bed.
    plate_scene = trimesh.Scene()
    plate_scene.add_geometry(s, node_name="Jeff Renaud sign", geom_name="sign")
    plate_scene.add_geometry(st, node_name="Stand", geom_name="stand")
    plate_scene.export(f"{out}/jeff-renaud-sign-single-color.3mf")
    print("3mf bounds mm:", np.round(plate_scene.bounds, 1).tolist())
    # Same plate as one STL (sign + stand as two separate bodies in one file).
    trimesh.util.concatenate([s, st]).export(f"{out}/jeff-renaud-sign-single-color-plate.stl")
