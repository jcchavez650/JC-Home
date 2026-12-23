"""Tapo C211 camera mount for the top edge of a TV (LG 86UN8570AUD).

Two printed parts:
  platform - sits on the TV; a small lip hooks over the front bezel
  jaw      - slides under the platform and grips the back of the TV

Run inside Blender (Scripting tab > open this file > Run Script), or headless:
  blender -b -P build_mount.py
  blender -b -P build_mount.py -- --tv-thickness 48     # trims the jaw to fit
  blender -b -P build_mount.py -- --render              # also draws previews

Axes, in mm:  x = along the TV,  y = 0 at the front of the bezel and + toward
the wall,  z = 0 at the top surface of the TV.
"""
import argparse
import math
import os
import sys

import bpy   # must come before bmesh when run as a plain Python module
import bmesh
from mathutils import Matrix, Vector

# ---- Measurements to change if something doesn't fit -----------------------
TV_THICKNESS = None      # top edge, front to back. None = adjustable, 14-70 mm
LIP_DROP = 8.0           # how far the lip hangs over the front bezel
JAW_DROP = 35.0          # how far the jaw reaches down behind the TV
PLATE_HOLES = (34, 41)   # range of screw spacing for the Tapo base plate
FIT = 0.3                # gap per side between sliding parts

# ---- Design ----------------------------------------------------------------
T_MIN, T_MAX = 14.0, 70.0
HEIGHT = 12.0            # platform thickness
HALF_W = 37.0            # half width under the camera
NECK_W = 22.0            # half width at the back
LIP_T = 3.0
CAM_Y = 34.0             # camera centre, back from the front of the TV

TONGUE_W = 24.0
TONGUE_T = 6.5
JAW_T = 5.0
JAW_W = 50.0
CHANNEL_H = TONGUE_T + 0.4
CHANNEL_Y = 12.0

M4_HOLE, M4_NUT_W, M4_NUT_H = 4.5, 7.3, 3.5
M3_HOLE, M3_NUT_W, M3_FLOOR = 3.4, 5.7, 5.0
SLOT_START = 12.0        # closest the clamp screw gets to the jaw face

COLLECTION = "Tapo C211 TV mount"
REFERENCE = "Reference - do not print"


# ---- Geometry helpers ------------------------------------------------------
def rounded(corners, inset=0.0, steps=10):
    """CCW corners (x, y, radius) -> outline points, optionally inset."""
    pts = [Vector(c[:2]) for c in corners]
    n, out = len(pts), []
    for i, (p, radius) in enumerate(zip(pts, (c[2] for c in corners))):
        a = (p - pts[i - 1]).normalized()
        b = (pts[(i + 1) % n] - p).normalized()
        cross = a.x * b.y - a.y * b.x
        turn = math.atan2(cross, a.dot(b))
        na, nb = Vector((-a.y, a.x)), Vector((-b.y, b.x))
        corner = p + (na + nb) * (inset / (1 + na.dot(nb)))
        if radius <= 0:
            out.append(corner)
            continue
        r = max(radius - math.copysign(inset, turn), 0.05)
        start = corner - a * (r * math.tan(abs(turn) / 2))
        side = math.copysign(1, turn)
        centre = start + na * (r * side)
        for k in range(steps + 1):
            out.append(centre + Matrix.Rotation(turn * k / steps, 2) @ (start - centre))
    return out


def rect(x0, x1, y0, y1, r=0.0):
    return [(x0, y0, r), (x1, y0, r), (x1, y1, r), (x0, y1, r)]


def circle(x, y, d, n=48):
    return [Vector((x + d / 2 * math.cos(2 * math.pi * k / n),
                    y + d / 2 * math.sin(2 * math.pi * k / n))) for k in range(n)]


def solid(name, layers, matrix=None):
    """Stack matching outlines [(z, points), ...] into a closed solid."""
    bm = bmesh.new()
    rings = [[bm.verts.new((p.x, p.y, z)) for p in pts] for z, pts in layers]
    n = len(rings[0])
    bm.faces.new(reversed(rings[0]))
    bm.faces.new(rings[-1])
    for lo, hi in zip(rings, rings[1:]):
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((lo[i], lo[j], hi[j], hi[i]))
    if matrix is not None:
        bm.transform(matrix)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    return bpy.data.objects.new(name, mesh)


def block(name, corners, z0, z1, matrix=None):
    pts = rounded(corners)
    return solid(name, [(z0, pts), (z1, pts)], matrix)


def combine(base, others, operation, collection):
    """Boolean `others` into `base`, then throw them away."""
    for other in others:
        collection.objects.link(other)
        mod = base.modifiers.new("bool", "BOOLEAN")
        mod.operation, mod.solver, mod.object = operation, "EXACT", other
    bpy.context.view_layer.update()
    evaluated = base.evaluated_get(bpy.context.evaluated_depsgraph_get())
    mesh = bpy.data.meshes.new_from_object(evaluated)
    base.modifiers.clear()
    old, base.data = base.data, mesh
    bpy.data.meshes.remove(old)
    mesh.name = base.name
    for other in others:
        bpy.data.meshes.remove(other.data)


# (local x, y, z) -> (x, z, y): outline drawn in the x-z plane, extruded in y
XZ = Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
# (local x, y, z) -> (y, z, x): outline drawn in the y-z plane, extruded in x
YZ = Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))


# ---- Parts -----------------------------------------------------------------
def clamp_y(tv):
    """The clamp screw sits behind the camera, and always behind the jaw."""
    return max(84.0, (tv or 0) + SLOT_START + 5)


def make_platform(col, tv):
    ys = clamp_y(tv)
    outline = [(HALF_W, -LIP_T, 4), (HALF_W, 50, 14), (NECK_W, 76, 14), (NECK_W, ys + 12, 5),
               (-NECK_W, ys + 12, 5), (-NECK_W, 76, 14), (-HALF_W, 50, 14), (-HALF_W, -LIP_T, 4)]
    body = solid("platform", [(0, rounded(outline)), (HEIGHT - 1, rounded(outline)),
                              (HEIGHT, rounded(outline, inset=1))])
    col.objects.link(body)
    lip = block("lip", [(-30, -LIP_DROP, 4), (30, -LIP_DROP, 4), (30, 2, 0), (-30, 2, 0)],
                -LIP_T, 0, XZ)
    combine(body, [lip], "UNION", col)

    half = TONGUE_W / 2 + FIT
    cuts = [block("channel", rect(-half, half, CHANNEL_Y, ys + 30), -5, CHANNEL_H)]
    hole = circle(0, ys, M4_HOLE)
    cuts.append(solid("clamp hole", [(-1, hole), (HEIGHT + 1, hole)]))
    near, far = PLATE_HOLES[0] / 2, PLATE_HOLES[1] / 2
    r, w, corner = M3_HOLE / 2, M3_NUT_W / 2, M3_NUT_W / math.sqrt(3)
    for s in (-1, 1):
        x0, x1 = sorted((s * near, s * far))
        cuts.append(block("plate slot", rect(x0 - r, x1 + r, CAM_Y - r, CAM_Y + r, r - 0.01),
                          -1, HEIGHT + 1))
        cuts.append(block("plate nut", rect(x0 - corner, x1 + corner, CAM_Y - w, CAM_Y + w),
                          -1, HEIGHT - M3_FLOOR))
        for y in (ys - 4, ys + 4):
            cuts.append(block("cable tie", rect(s * 17 - 2.5, s * 17 + 2.5, y - 1, y + 1),
                              -1, HEIGHT + 1))
    combine(body, cuts, "DIFFERENCE", col)
    return body


def make_jaw(col, tv, at):
    """`tv` sizes the tongue; `at` is where the jaw is drawn."""
    ys = clamp_y(tv)
    if tv is None:
        near, far = SLOT_START, ys - T_MIN
    else:                                       # +-5 mm around the measurement
        near, far = max(SLOT_START, ys - tv - 5), ys - tv + 5
    corner = M4_NUT_W / math.sqrt(3)
    length = far + corner + 3.8
    z0, z1, half = CHANNEL_H - TONGUE_T, CHANNEL_H, TONGUE_W / 2

    jaw = block("jaw", [(-half, at, 0), (half, at, 0), (half, at + length, 4),
                        (-half, at + length, 4)], z0, z1)
    col.objects.link(jaw)
    flare = JAW_W / 2 - half
    plate = block("plate", [(-JAW_W / 2, -JAW_DROP, 5), (JAW_W / 2, -JAW_DROP, 5),
                            (JAW_W / 2, -0.5 - flare, 3), (half, -0.5, 0), (half, z0 + 2, 0),
                            (-half, z0 + 2, 0), (-half, -0.5, 0), (-JAW_W / 2, -0.5 - flare, 3)],
                  at, at + JAW_T, XZ)
    ribs = [block("rib", [(at + 2, -25, 0), (at + JAW_T, -25, 0), (at + 25, z0, 0),
                          (at + 25, z0 + 1, 0), (at + 2, z0 + 1, 0)], x, x + 4, YZ)
            for x in (-half, half - 4)]
    combine(jaw, [plate] + ribs, "UNION", col)

    r, w = M4_HOLE / 2, M4_NUT_W / 2
    combine(jaw, [
        block("slot", rect(-r, r, at + near - r, at + far + r, r - 0.01), z0 - 1, z1 + 1),
        block("nut track", rect(-w, w, at + near - corner, at + far + corner),
              z0 - 1, z0 + M4_NUT_H),
    ], "DIFFERENCE", col)
    return jaw


def make_reference(col, at):
    """Rough stand-ins so the assembly is easy to read. Not for printing."""
    tv = block("TV top edge", rect(-170, 170, 0, at, 2), -110, 0)
    plate = circle(0, CAM_Y, 55)
    base = solid("Tapo base plate", [(HEIGHT, plate), (HEIGHT + 4, plate)])
    foot = circle(0, CAM_Y, 62)
    stand = solid("C211 stand", [(HEIGHT + 4, foot), (HEIGHT + 48, foot)])
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=48, v_segments=24, radius=42)
    bm.transform(Matrix.Translation((0, CAM_Y, HEIGHT + 117.7 - 42)))
    mesh = bpy.data.meshes.new("C211 head")
    bm.to_mesh(mesh)
    bm.free()
    mesh.shade_smooth()
    head = bpy.data.objects.new("C211 head", mesh)
    lens = block("C211 lens", [(-17, HEIGHT + 59, 16), (17, HEIGHT + 59, 16),
                               (17, HEIGHT + 93, 16), (-17, HEIGHT + 93, 16)],
                 CAM_Y - 43.4, CAM_Y - 30, XZ)
    screw = circle(0, 0, 8)
    bolt = solid("M4 screw", [(HEIGHT, screw), (HEIGHT + 2.6, screw)],
                 Matrix.Translation((0, clamp_y(None), 0)))
    for obj in (tv, base, stand, head, lens, bolt):
        col.objects.link(obj)


# ---- Output ----------------------------------------------------------------
def export_stl(obj, path):
    """Both parts print upside down: flat top on the bed, no supports."""
    mesh = obj.data.copy()
    mesh.transform(Matrix.Rotation(math.pi, 4, "X"))
    lo = [min(v.co[i] for v in mesh.vertices) for i in range(3)]
    hi = [max(v.co[i] for v in mesh.vertices) for i in range(3)]
    mesh.transform(Matrix.Translation((-(lo[0] + hi[0]) / 2, -(lo[1] + hi[1]) / 2, -lo[2])))
    temp = bpy.data.objects.new("export", mesh)
    bpy.context.scene.collection.objects.link(temp)
    bpy.ops.object.select_all(action="DESELECT")
    temp.select_set(True)
    bpy.context.view_layer.objects.active = temp
    bpy.ops.wm.stl_export(filepath=path, export_selected_objects=True)
    bpy.data.meshes.remove(mesh)
    print("wrote %s  (%.1f x %.1f x %.1f mm)" % (path, *(h - l for l, h in zip(lo, hi))))


def paint(name, color, objects, rough=0.5):
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    mat.diffuse_color = (*color, 1)
    if bpy.app.version < (5, 0, 0):             # always on from 5.0
        mat.use_nodes = True
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*color, 1)
    bsdf.inputs["Roughness"].default_value = rough
    for obj in objects:
        obj.data.materials.clear()
        obj.data.materials.append(mat)


def render(folder):
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 16
    scene.cycles.use_denoising = True
    scene.view_settings.view_transform = "Standard"
    scene.render.resolution_x, scene.render.resolution_y = 1400, 1100
    world = scene.world or bpy.data.worlds.new("World")
    scene.world = world
    if bpy.app.version < (5, 0, 0):
        world.use_nodes = True
    world.node_tree.nodes["Background"].inputs[0].default_value = (0.85, 0.88, 0.92, 1)
    world.node_tree.nodes["Background"].inputs[1].default_value = 0.6
    sun = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", "SUN"))
    sun.data.energy, sun.data.angle = 2.5, 0.2
    cam = bpy.data.objects.new("View", bpy.data.cameras.new("View"))
    cam.data.lens, cam.data.clip_end = 60, 5000
    scene.collection.objects.link(sun)
    scene.collection.objects.link(cam)
    scene.camera = cam
    views = {"front": ((260, -430, 230), (0, 30, 25)), "back": ((260, 500, 110), (0, 45, 45))}
    for name, (eye, target) in views.items():
        cam.location = eye
        cam.rotation_euler = (Vector(target) - Vector(eye)).to_track_quat("-Z", "Y").to_euler()
        sun.rotation_euler = (Vector((0, 0, 0)) - Vector((eye[0] * .3, eye[1], 500))
                              ).to_track_quat("-Z", "Y").to_euler()
        scene.render.filepath = os.path.join(folder, "preview-%s.png" % name)
        bpy.ops.render.render(write_still=True)


def fresh_collection(name, parent):
    old = bpy.data.collections.get(name)
    if old:
        for obj in list(old.objects):
            bpy.data.objects.remove(obj)
        bpy.data.collections.remove(old)
    col = bpy.data.collections.new(name)
    parent.children.link(col)
    return col


def main():
    here = os.path.dirname(os.path.abspath(globals().get("__file__", "")))
    if not os.path.isfile(os.path.join(here, "build_mount.py")):    # run from the Text Editor
        opened = [bpy.path.abspath(t.filepath) for t in bpy.data.texts
                  if os.path.basename(t.filepath) == "build_mount.py"]
        here = os.path.dirname(opened[0] if opened else bpy.data.filepath) or os.path.expanduser("~")
    parser = argparse.ArgumentParser(prog="build_mount.py")
    parser.add_argument("--tv-thickness", type=float, default=TV_THICKNESS)
    parser.add_argument("--out", default=here)
    parser.add_argument("--render", action="store_true")
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    tv = args.tv_thickness
    if tv is not None and not T_MIN <= tv <= 100:
        parser.error("--tv-thickness must be between %g and 100 mm" % T_MIN)

    if bpy.app.background:                      # never wipe a scene that's open in the UI
        bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 0.001
    scene.unit_settings.length_unit = "MILLIMETERS"

    at = tv or 45.0                             # 45 is only for the picture
    parts = fresh_collection(COLLECTION, scene.collection)
    platform, jaw = make_platform(parts, tv), make_jaw(parts, tv, at)
    ref = fresh_collection(REFERENCE, scene.collection)
    make_reference(ref, at)
    paint("Mount", (0.9, 0.32, 0.05), [platform])
    paint("Jaw", (0.05, 0.35, 0.65), [jaw])
    paint("TV", (0.02, 0.02, 0.025), [o for o in ref.objects if "TV" in o.name or "lens" in o.name], 0.35)
    paint("Camera", (0.85, 0.85, 0.85), [o for o in ref.objects if "head" in o.name or "stand" in o.name])
    paint("Metal", (0.45, 0.45, 0.48), [o for o in ref.objects if "plate" in o.name or "M4" in o.name])

    stl = os.path.join(args.out, "stl")
    os.makedirs(stl, exist_ok=True)
    export_stl(platform, os.path.join(stl, "platform.stl"))
    export_stl(jaw, os.path.join(stl, "jaw.stl"))
    if args.render:
        render(args.out)
    if bpy.app.background:
        bpy.context.preferences.filepaths.save_version = 0
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(args.out, "tapo-tv-mount.blend"),
                                    compress=True)


if __name__ == "__main__":
    main()
