"""Realme GT 2 Pro, mm. Run with the original funda_realme_gt_2_pro.stl as argv[1]."""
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


def finish(part, camera=False):
    # Subdivide before warping: otherwise the long straight rails have no samples.
    raw = part.simplify(0.01).to_mesh()
    mesh = resample(tm.Trimesh(raw.vert_properties[:, :3], raw.tri_verts))
    v = mesh.vertices.copy()
    x, y, z = v.T.copy()
    from scipy.sparse import coo_matrix
    edges = mesh.edges
    adj = coo_matrix((np.ones(len(edges)), edges.T), shape=(len(v), len(v))).tocsr()
    n = adj @ mesh.vertex_normals
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-8)
    if not camera:
        # Distance from the corner centres, with a continuous fade along both rails.
        q = np.maximum(np.abs(v[:, :2]) - [29.36, 73.5], 0)
        radius = np.linalg.norm(q, axis=1)
        radial = np.sign(v[:, :2])*q / np.maximum(radius[:, None], 0.001)
        corner = blend((np.abs(x)-13)/16)*blend((np.abs(y)-57)/16)
        outer = blend((radius-8.03)/1.28)
        v[:, :2] += radial*(2*corner*outer)[:, None]
        v[:, 2] += 0.9*corner*blend((z-7.6)/1.7)
        # Interior fillets point towards the phone; the back faces down.
        facing = (n[:, :2]*radial).sum(axis=1)
        exposed = (facing > 0.25) | (n[:, 2] < -0.5) | (z > 9.26)
        exposed |= (np.abs(n[:, 1]) > .8) & (np.abs(y) < 70) & (facing > -.1)
        exposed |= (np.abs(n[:, 0]) > .8) & (np.abs(x) < 34) & (z < -.12)
        exposed &= ~((z >= -.01) & (z < 9.26) & (facing < .15) & (n[:, 2] > .1))
    else:
        exposed = (z < -.04) & (n[:, 2] < .1)
    # Bake grain into the STL. On the bed use recessed grain instead of peaks.
    rng = np.random.default_rng(435)
    grain = rng.uniform(-.125, .125, len(v))
    # Fade at sharp cut edges so adjacent faces cannot cross.
    agreement = (n[edges[:, 0]] * n[edges[:, 1]]).sum(axis=1)
    safe = np.ones(len(v))
    np.minimum.at(safe, edges[:, 0], agreement)
    grain *= blend((safe-.82)/.17)
    bed = (z < z.min()+.04) & (n[:, 2] < -.97)
    grain[bed] = -np.maximum(0, 2*grain[bed])
    n[bed] = [0, 0, -1]
    v += n*(grain*exposed)[:, None]
    v[:, 2] = np.maximum(v[:, 2], z.min())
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


def main(src):
    original = tm.load_mesh(src)
    assert original.is_volume and np.allclose(original.extents, [77.7, 166, 11.2], atol=.02)
    original.apply_translation([-original.bounds[:, 0].mean(), -original.bounds[:, 1].mean(), 0])
    body = M(md.Mesh(np.array(original.vertices, np.float32), np.array(original.faces, np.uint32)))
    lens = hole(body, -.75).simplify(.01)
    frame = lens.offset(1.65, circular_segments=48)
    camera = (body ^ slab(frame)) + slab(frame-lens, -2.4, -1.05)
    # Remove the flexible snap-over lip. Keep the donor's microphone and USB openings.
    inside = hole(body, 7.6).simplify(.025).offset(.73, circular_segments=48)
    lip = inside.offset(1.30, circular_segments=48) - inside
    shell = (body - slab(rect(-50,-90,50,90), 7.51)) - slab(inside, 6.05)
    shell += slab(lip, 7.48, 9.3)
    # Rounded L-shaped back, with separate side stops for power and volume.
    top = rect(-47,-92,47,-67,4) + rect(-44,-90,5,-26,5) + rect(32,-87,44,-36.8,4)
    top = top.offset(4).offset(-4) - frame.offset(.6)
    top -= rect(-49,-30.4,-32,0,2)
    bottom = rect(-45,61,45,92,5)
    for key, part in [('top', shell ^ slab(top)), ('bottom', shell ^ slab(bottom)), ('camera', camera)]:
        print(key, part.status(), [round(a.volume(), 2) for a in part.decompose()], flush=True)
        assert len(part.decompose()) == 1
        mesh = finish(part, key == 'camera')
        path = OUT / f'realme_{key}.stl'
        mesh.export(path)
        check = tm.load_mesh(path)
        print(key, check.is_volume, check.body_count, check.bounds.round(3), len(check.faces), flush=True)
        assert check.is_volume and check.body_count == 1


if __name__ == '__main__':
    main(sys.argv[1])
