"""Pass funda_realme_gt_2_pro.stl as argv[1]. Dimensions in mm.

Derived from Acuario2006, realme gt 2 pro case, CC BY:
https://www.thingiverse.com/thing:5522581
Two adhesive bumpers with exterior grain and an open camera cutout.
"""
from pathlib import Path
import sys
import subprocess
import tempfile
import manifold3d as md
import numpy as np
import trimesh as tm

OUT = Path(__file__).resolve().parents[1] / 'stl'
CS = md.CrossSection
M = md.Manifold


def rect(x0, y0, x1, y1, r=0):
    core = CS.square((x1-x0-2*r, y1-y0-2*r)).translate((x0+r, y0+r))
    return core.offset(r, circular_segments=48) if r else core


def slab(shape, z0=-5, z1=15):
    return shape.extrude(z1-z0).translate((0, 0, z0))


def hole(solid, z):
    paths = solid.slice(z).to_polygons()
    assert len(paths) == 2
    return CS([min(paths, key=lambda a: np.ptp(a[:, 0]))], md.FillRule.EvenOdd)


def blend(t):
    t = np.clip(t, 0, 1)
    return t*t*(3-2*t)


def finish(part):
    # Subdivide before warping: otherwise the long straight rails have no samples.
    raw = part.simplify(0.01).to_mesh()
    mesh = resample(tm.Trimesh(raw.vert_properties[:, :3], raw.tri_verts))
    v = mesh.vertices.copy()
    x, y, z = v.T.copy()
    from scipy.sparse import coo_matrix
    edges = mesh.edges
    adj = coo_matrix((np.ones(len(edges)), edges.T), shape=(len(v), len(v))).tocsr()
    # Ease exposed cut edges in 3D before applying grain. Keep the glue
    # surface, camera opening and the original port walls out of the filter.
    rail = blend((np.abs(x)-32)/3)
    ends = np.where(y < 0, blend((y+49)/7), blend((75-y)/5))
    weight = np.maximum(blend((z-7.6)/1.1), rail*ends*blend((z+1.4)/1.8))
    weight = np.maximum(weight, blend((np.abs(x)-33)/3)*blend((z-6.7)/1.4))
    degree = np.asarray(adj.sum(axis=1))
    for _ in range(14):
        v += .45*weight[:, None]*(adj @ v / degree - v)
    mesh.vertices = v.copy()
    x, y, z = v.T.copy()
    n = adj @ mesh.vertex_normals
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-8)
    # Distance from the corner centres, with a continuous fade along both rails.
    q = np.maximum(np.abs(v[:, :2]) - [29.36, 73.5], 0)
    radius = np.linalg.norm(q, axis=1)
    radial = np.sign(v[:, :2])*q / np.maximum(radius[:, None], 0.001)
    corner = blend((np.abs(x)-13)/16)*blend((np.abs(y)-57)/16)
    outer = blend((radius-8.03)/1.28)
    # Roll the reinforcement into the back over 4.5 mm instead of reaching
    # full thickness at the donor's sharp shoulder. Leave the seat untouched.
    height = np.clip((z + 1.5) / 4.5, 0, 1)
    roll = 1 - (1 - height)**2
    grow = 2*corner*outer*roll
    # Continue the lower free-edge arc right across the extra 2 mm of pad.
    # Without this limit the reinforcement bulges out at the tangent.
    lower = (y > 0) & (y < 72.5)
    cap = 29.35 + np.sqrt(np.maximum(0, 11.5**2 - (72.5-y[lower])**2))
    grow[lower] = np.minimum(grow[lower], np.maximum(0, cap-np.abs(x[lower])))
    v[:, :2] += radial*grow[:, None]
    v[:, 2] += 0.9*corner*blend((z-7.6)/1.7)
    # Follow the rounded seat around the side instead of cutting the pad
    # off at z=0. Fade through the wall, never through the glue surface.
    dx = np.maximum(np.abs(x)-31.05, 0)
    depth = np.hypot(dx, np.maximum(6.3-z, 0)) - 6.3
    rear = blend((np.abs(x)-10)/17)*blend((np.abs(y)-55)/15)
    rear *= 1-blend((np.abs(x)-28)/12)
    through_wall = blend(np.maximum(-z, depth)/1.45)
    v[:, 2] -= 2.0*rear*through_wall*(1-blend((z+1.5)/7.5))
    # Interior fillets point towards the phone; the back faces down.
    facing = (n[:, :2]*radial).sum(axis=1)
    exposed = (facing > 0.25) | (n[:, 2] < -0.5) | (z > 9.26)
    exposed |= (np.abs(n[:, 1]) > .8) & (np.abs(y) < 70) & (facing > -.1)
    exposed |= (np.abs(n[:, 0]) > .8) & (np.abs(x) < 34) & (z < -.12)
    exposed &= ~((z >= -.01) & (z < 9.26) & (facing < .15) & (n[:, 2] > .1))
    # Bake grain into the STL. On the bed use recessed grain instead of peaks.
    rng = np.random.default_rng(435)
    grain = rng.uniform(-.125, .125, len(v))
    # Fade at sharp cut edges so adjacent faces cannot cross.
    agreement = (n[edges[:, 0]] * n[edges[:, 1]]).sum(axis=1)
    safe = np.ones(len(v))
    np.minimum.at(safe, edges[:, 0], agreement)
    grain *= blend((safe-.82)/.17)
    bed = (v[:, 2] < v[:, 2].min()+.04) & (n[:, 2] < -.97)
    grain[bed] = -np.maximum(0, 2*grain[bed])
    n[bed] = [0, 0, -1]
    v += n*(grain*exposed)[:, None]
    v[:, 2] = np.maximum(v[:, 2], -3.5)
    mesh.vertices = v
    mesh.apply_translation([0, 0, -mesh.bounds[0, 2]])
    return mesh

def resample(mesh):
    # Uniform samples before deformation, including on the large planar faces.
    with tempfile.TemporaryDirectory() as tmp:
        raw = Path(tmp) / 'raw.stl'
        mesh.export(raw)
        path = Path(tmp) / 'uniform.stl'
        code = f'''
import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.wm.stl_import(filepath={str(raw)!r})
obj = bpy.context.object
obj.data.remesh_voxel_size = .22
obj.data.use_remesh_preserve_volume = False
obj.data.use_remesh_fix_poles = True
bpy.ops.object.voxel_remesh()
bpy.ops.wm.stl_export(filepath={str(path)!r}, export_selected_objects=True)
'''
        subprocess.run(['blender', '-b', '-t', '8', '--factory-startup',
                        '--python-exit-code', '1', '--python-expr', code], check=True)
        final = tm.load_mesh(path)
        assert final.is_volume and final.body_count == 1
        return final

def corner_trim(edge, side, direction, radius=11.5):
    """Same tangent quarter circle at all three open rear corners."""
    x = side * ((40.85 if direction < 0 else 38.85) - radius)
    y = edge - direction * radius
    x0, x1 = sorted((x, side * 46))
    y0, y1 = sorted((y, edge + direction))
    return rect(x0, y0, x1, y1) - CS.circle(radius, 192).translate((x, y))


def round_rail_tip(edge, direction, x0, x1, radius=5.0):
    """Quarter round in the YZ side view, tangent to the screen lip at Z=9.3."""
    yc = edge - direction * radius
    zc = 9.3 - radius
    lo, hi = sorted((yc, edge + direction * 8))
    waste = rect(lo, zc, hi, 12) - CS.circle(radius, 128).translate((yc, zc))
    # Local profile axes (Y, Z), extrusion along X.
    return waste.extrude(x1-x0).transform([[0, 0, 1, x0], [1, 0, 0, 0], [0, 1, 0, 0]])


def main(src):
    original = tm.load_mesh(src)
    assert original.is_volume and np.allclose(original.extents, [77.7, 166, 11.2], atol=.02)
    shift = [-original.bounds[:, 0].mean(), -original.bounds[:, 1].mean(), 0]
    original.apply_translation(shift)
    body = M(md.Mesh(np.array(original.vertices, np.float32), np.array(original.faces, np.uint32)))
    aperture = hole(body, -.75).simplify(.01)
    # Remove the flexible snap-over lip. Keep the donor's microphone and USB openings.
    inside = hole(body, 7.6).simplify(.025).offset(.73, circular_segments=48)
    lip = inside.offset(1.30, circular_segments=48) - inside
    shell = (body - slab(rect(-50,-90,50,90), 7.51)) - slab(inside, 6.05)
    shell += slab(lip, 7.48, 9.3)
    # Rounded L-shaped back, with separate side stops for power and volume.
    # Constant-width camera surround: offset the aperture, not a second
    # independently rounded rectangle. Both arcs have the same centre.
    window = aperture.offset(.45, circular_segments=128)
    surround = window.offset(4.7, circular_segments=128)
    top = rect(-47,-92,47,-67,4) + rect(-44,-90,-15,-26.05,4) + surround
    top += rect(32,-87,38.85,-36.8,3.42)
    top = top.offset(4).offset(-4) - window
    top -= corner_trim(-26.05, -1, 1)
    bottom = rect(-45,61,45,92,5)
    for side in (-1, 1):
        bottom -= corner_trim(61, side, -1)
    top_part = shell ^ slab(top)
    top_part -= round_rail_tip(-31.8, 1, -45, 0)
    top_part -= round_rail_tip(-36.8, 1, 0, 45)
    bottom_part = (shell ^ slab(bottom)) - round_rail_tip(64.4, -1, -45, 45)
    for key, part in [('top', top_part), ('bottom', bottom_part)]:
        print(key, part.status(), [round(a.volume(), 2) for a in part.decompose()], flush=True)
        assert len(part.decompose()) == 1
        mesh = finish(part)
        path = OUT / f'realme_{key}.stl'
        mesh.export(path)
        check = tm.load_mesh(path)
        print(key, check.is_volume, check.body_count, check.bounds.round(3), len(check.faces), flush=True)
        assert check.is_volume and check.body_count == 1


if __name__ == '__main__':
    main(sys.argv[1])
