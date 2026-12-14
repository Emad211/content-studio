"""Deterministic Blender scene template (isometric pipeline, ink/orange studio look) - copy, edit the SCENE section, render.

Run headless (Blender 5.2 LTS, EEVEE only; GPU used automatically):
  $STUDIO_TOOLBOX\\blender\\blender.exe -b --factory-startup -P tools/blender_scene_template.py -- --out projects/x/frames --frames 48 --size 960x540 [--samples 24]
then:
  ffmpeg -framerate 24 -i projects/x/frames/f_%04d.png -c:v libx264 -pix_fmt yuv420p -crf 16 projects/x/blender.mp4
Rules: everything is a function of the frame number (keyframes only, no random without seed, no drivers on time); light/camera
set explicitly; materials via node inputs (never material.diffuse_color); look nodes up by TYPE not name.
Verified on 5.2.3: engines ['BLENDER_EEVEE'], formats PNG/JPEG/OPEN_EXR/... (no FFMPEG in image formats -> use PNG + ffmpeg).
"""
import math, sys
import bpy
from mathutils import Vector

# ---------- args ----------
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
def arg(name, default):
    return argv[argv.index(name) + 1] if name in argv else default
OUT = arg("--out", "//frames"); NFR = int(arg("--frames", 48)); W, H = map(int, arg("--size", "960x540").split("x")); SAMPLES = int(arg("--samples", 24))
FPS = 24

# ---------- clean scene ----------
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = "BLENDER_EEVEE"
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = W, H, 100
sc.render.fps = FPS; sc.frame_start, sc.frame_end = 1, NFR
sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_mode = "RGB"
sc.render.filepath = OUT.rstrip("/\\") + "/f_"
try: sc.eevee.taa_render_samples = SAMPLES
except Exception: pass
sc.view_settings.view_transform = "Standard"      # no filmic surprises: colours stay what we set

# ---------- helpers ----------
def mat(name, rgb, rough=0.55, metal=0.0, emit=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*rgb, 1); b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    if emit:
        b.inputs["Emission Color"].default_value = (*rgb, 1); b.inputs["Emission Strength"].default_value = emit
    return m
def box(name, size, loc, m):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc); o = bpy.context.active_object; o.name = name
    o.scale = size; o.data.materials.append(m)
    bev = o.modifiers.new("bevel", "BEVEL"); bev.width = 0.04; bev.segments = 2
    return o
def ease(fcurves, interp="BEZIER"):
    for fc in fcurves:
        for kp in fc.keyframe_points: kp.interpolation = interp

# ---------- SCENE (edit below) ----------
GROUND = (0.62, 0.64, 0.68); DARK = (0.10, 0.11, 0.14); ACCENT = (1.0, 0.35, 0.08)
bpy.context.scene.world = bpy.data.worlds.new("w"); bpy.context.scene.world.use_nodes = True
bg = next(n for n in bpy.context.scene.world.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs["Color"].default_value = (*GROUND, 1); bg.inputs["Strength"].default_value = 0.40   # world acts as the soft fill; 1.0 blows everything out in Standard view

bpy.ops.mesh.primitive_plane_add(size=80, location=(0, 0, 0)); ground = bpy.context.active_object
ground.data.materials.append(mat("ground", GROUND, 1.0))

dark = mat("dark", DARK, 0.5); acc = mat("accent", ACCENT, 0.4, emit=0.15)
nodes = [box("n%d" % i, (2.6, 2.6, 0.6), (x, y, 0.3), dark) for i, (x, y) in enumerate([(0, 0), (7, 0), (7, 7)])]
cable_pts = [(0, 0), (7, 0), (7, 7)]
for (x0, y0), (x1, y1) in zip(cable_pts, cable_pts[1:]):
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; lx, ly = abs(x1 - x0) - 2.6, abs(y1 - y0) - 2.6
    box("cable", (max(lx, 0.5), max(ly, 0.5), 0.12), (cx, cy, 0.06), acc)
packet = box("packet", (0.55, 0.55, 0.55), (0, 0, 1.2), acc)
# animate packet along the path (pure keyframes, bezier ease)
keys = [(1, (0, 0, 1.2)), (NFR * 0.45, (7, 0, 1.2)), (NFR, (7, 7, 1.2))]
for f, p in keys:
    packet.location = p; packet.keyframe_insert("location", frame=int(f))
ease(packet.animation_data.action.fcurves) if hasattr(packet.animation_data.action, "fcurves") else None

# light: one soft key (sun) + world fill; soft shadows via sun angle
sun = bpy.data.lights.new("key", "SUN"); sun.energy = 2.0; sun.angle = math.radians(8)
so = bpy.data.objects.new("key", sun); bpy.context.collection.objects.link(so); so.rotation_euler = (math.radians(50), 0, math.radians(-35))
# camera: orthographic isometric (35.264 deg pitch, 45 deg yaw), looks at the middle of the pipeline
cam = bpy.data.cameras.new("cam"); cam.type = "ORTHO"; cam.ortho_scale = 15
co = bpy.data.objects.new("cam", cam); bpy.context.collection.objects.link(co); sc.camera = co
target = Vector((3.5, 3.5, 0.5)); d = 30
co.location = target + Vector((d, -d, d * 0.8165 * 1.0))
direction = target - co.location; co.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()

# ---------- render ----------
bpy.ops.render.render(animation=True)
print("RENDERED", NFR, "frames ->", OUT)
