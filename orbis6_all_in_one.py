# ORBIS-6 renders and exploded-view animation for Blender 4.x
# How to use:
#   1. Open Blender, go to the Scripting tab, click New, paste this whole file.
#   2. Change GLB_PATH and OUT_DIR below to match your computer.
#   3. Click Run Script (the play button).
# It imports the model, sets up lights and cameras, renders the four
# required views as PNGs, then renders the exploded-view animation as MP4.

import bpy, math, os
from mathutils import Vector

# ---------------- settings you can change ----------------
GLB_PATH = r"C:\Users\Adriza Banerji\Downloads\ORBIS-6_AUV.glb"   # where you saved the .glb
OUT_DIR  = r"C:\Users\Adriza Banerji\Downloads\ORBIS6_renders"    # where images and video go
ENGINE   = "EEVEE"      # "EEVEE" is fast; "CYCLES" looks better but is much slower
DO_STILLS = True        # render iso, top, front, side PNGs
DO_ANIM   = True        # render the exploded-view MP4
RES_X, RES_Y = 1920, 1080
FPS = 24
CYCLES_SAMPLES = 96
# ----------------------------------------------------------

if not os.path.isfile(GLB_PATH):
    raise FileNotFoundError("Can't find the model at " + GLB_PATH + " - check GLB_PATH at the top of the script")
os.makedirs(OUT_DIR, exist_ok=True)
scene = bpy.context.scene

# fresh scene
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)
bpy.ops.import_scene.gltf(filepath=GLB_PATH)
parts = {o.name: o for o in scene.objects if o.type == 'MESH'}
# detach parts from the imported root so they can be moved in metres in world space
for o in parts.values():
    mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw

def centre(o):
    bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
    return sum(bb, Vector()) / 8

# ---------- materials: make metal look like metal, acrylic look clear ----------
def tune(o, metallic=None, rough=None, alpha=None, emit=None):
    for slot in o.material_slots:
        m = slot.material
        if not m or not m.use_nodes:
            continue
        b = m.node_tree.nodes.get("Principled BSDF")
        if not b:
            continue
        if metallic is not None: b.inputs["Metallic"].default_value = metallic
        if rough is not None:    b.inputs["Roughness"].default_value = rough
        if alpha is not None:
            b.inputs["Alpha"].default_value = alpha
            if hasattr(m, "surface_render_method"):
                m.surface_render_method = 'BLENDED'
            if hasattr(m, "blend_method"):
                m.blend_method = 'BLEND'
        if emit is not None:
            key = "Emission Color" if "Emission Color" in b.inputs else "Emission"
            b.inputs[key].default_value = emit
            b.inputs["Emission Strength"].default_value = 3.0

for n, o in parts.items():
    if n.startswith(("Hub", "Electronics_Base", "Electronics_Top", "Neck", "Dome_Flange",
                     "Battery_Cup", "Battery_Cap", "DownCam_Cap")):
        tune(o, metallic=0.85, rough=0.3)
    elif n.startswith(("Electronics_Tube", "Dome_Shell", "DownCam_Tube", "DownCam_Window", "RimBand_Bumper")):
        tune(o, metallic=0.0, rough=0.05, alpha=0.25)
    elif n.startswith("Disc_Sector"):
        tune(o, metallic=0.0, rough=0.45, alpha=0.9)
    elif n.startswith("RimBand_LED"):
        tune(o, emit=(1.0, 0.75, 0.2, 1.0))
    elif n.startswith(("Vertical_Thruster", "Tangential_Thruster")):
        tune(o, metallic=0.2, rough=0.4)

# ---------- world and lights ----------
world = scene.world or bpy.data.worlds.new("World")
scene.world = world
world.use_nodes = True
world.node_tree.nodes["Background"].inputs[0].default_value = (0.86, 0.9, 0.92, 1)
world.node_tree.nodes["Background"].inputs[1].default_value = 0.6

def area(name, loc, size, power, color=(1, 1, 1)):
    d = bpy.data.lights.new(name, 'AREA'); d.size = size; d.energy = power; d.color = color
    o = bpy.data.objects.new(name, d); scene.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = (Vector((0, 0, 0)) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return o
area("Key",  (1.6, -1.2, 1.8), 1.5, 400)
area("Fill", (-1.8, -0.6, 0.8), 2.0, 150, (0.85, 0.92, 1.0))
area("Rim",  (0.0, 2.0, 1.4), 1.2, 250)

# ---------- render settings ----------
if ENGINE == "CYCLES":
    scene.render.engine = 'CYCLES'
    scene.cycles.samples = CYCLES_SAMPLES
    scene.cycles.use_denoising = True
else:
    try:
        scene.render.engine = 'BLENDER_EEVEE_NEXT'
    except TypeError:
        scene.render.engine = 'BLENDER_EEVEE'
scene.render.resolution_x, scene.render.resolution_y = RES_X, RES_Y
scene.render.fps = FPS
scene.view_settings.view_transform = 'AgX' if 'AgX' in [v.identifier for v in scene.view_settings.bl_rna.properties['view_transform'].enum_items] else 'Filmic'

# ---------- cameras ----------
def camera(name, loc, target=(0, 0, 0.0), ortho=None, lens=50):
    d = bpy.data.cameras.new(name)
    if ortho:
        d.type = 'ORTHO'; d.ortho_scale = ortho
    else:
        d.lens = lens
    d.clip_end = 100
    o = bpy.data.objects.new(name, d); scene.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return o

# The vehicle's front is +Y, up is +Z. Front view looks from the front.
iso   = camera("Cam_Isometric", (-1.25, 1.25, 1.02), target=(0, 0, -0.02), ortho=0.95)
top   = camera("Cam_Top",   (0, 0, 3), ortho=1.05)
top.rotation_euler = (0, 0, 0)   # looking straight down, front of the vehicle at the top of the image
front = camera("Cam_Front", (0, 3, 0.014), target=(0, 0, 0.014), ortho=0.7)
side  = camera("Cam_Side",  (3, 0, 0.014), target=(0, 0, 0.014), ortho=0.7)

if DO_STILLS:
    for cam, fname in [(iso, "1_isometric"), (top, "2_top"), (front, "3_front"), (side, "4_side")]:
        scene.camera = cam
        scene.frame_set(1)
        scene.render.filepath = os.path.join(OUT_DIR, fname + ".png")
        if hasattr(scene.render.image_settings, "media_type"):   # Blender 5.x
            scene.render.image_settings.media_type = 'IMAGE'
        scene.render.image_settings.file_format = 'PNG'
        bpy.ops.render.render(write_still=True)

# ---------- exploded-view animation ----------
# Each part gets an exploded offset (metres) and a start frame, so they fly out in order.
def radial(o, dist, dz=0.0):
    c = centre(o); v = Vector((c.x, c.y, 0))
    v = v.normalized() * dist if v.length > 1e-6 else Vector()
    return Vector((v.x, v.y, dz))

plan = {}   # name -> (offset, start_frame)
for n, o in parts.items():
    if n.startswith("RimBand"):                 plan[n] = (Vector((0, 0, 0.14)), 20)
    elif n == "PanTilt_Camera":                 plan[n] = (Vector((0, 0, 0.46)), 30)
    elif n == "Dome_Shell":                     plan[n] = (Vector((0, 0, 0.38)), 30)
    elif n == "Dome_Flange":                    plan[n] = (Vector((0, 0, 0.33)), 30)
    elif n == "Neck":                           plan[n] = (Vector((0, 0, 0.28)), 34)
    elif n == "Electronics_Top_Cap":            plan[n] = (Vector((0, 0, 0.23)), 38)
    elif n == "Electronics_Tube":               plan[n] = (Vector((0, 0, 0.17)), 42)
    elif n == "Electronics_Base_Flange":        plan[n] = (Vector((0, 0, 0.10)), 46)
    elif n == "Trim_Ballast_0.6kg":             plan[n] = (Vector((0, 0, -0.40)), 30)
    elif n == "Battery_Cup":                    plan[n] = (Vector((0, 0, -0.31)), 34)
    elif n == "Battery_Pack":                   plan[n] = (Vector((0, 0, -0.20)), 38)
    elif n == "Battery_Cap":                    plan[n] = (Vector((0, 0, -0.10)), 42)
    elif n.startswith("Skid"):                  plan[n] = (Vector((0, 0, -0.13)), 50)
    elif n.startswith("DownCam") or n == "Gripper": plan[n] = (radial(o, 0.06, -0.20), 50)
    elif n.startswith("Disc_Sector"):           plan[n] = (radial(o, 0.13), 60)
    elif n.startswith("Vertical_Thruster"):     plan[n] = (radial(o, 0.13, 0.06), 64)
    elif n.startswith("Tangential_Thruster"):   plan[n] = (radial(o, 0.18), 64)
    elif n.startswith("Grille"):
        t = parts["Tangential_Thruster_" + n.split("_")[1]]
        axial = (centre(o) - centre(t)); axial.z = 0
        plan[n] = (radial(t, 0.18) + axial.normalized() * 0.07, 68)
    else:                                       plan[n] = (Vector((0, 0, 0)), 1)   # hub frame stays put

MOVE = 30            # frames each part takes to slide out
HOLD_END = 150       # last frame of the fully exploded hold
BACK = 60            # frames to reassemble
END = HOLD_END + BACK + 30
scene.frame_start, scene.frame_end = 1, END

for n, o in parts.items():
    off, start = plan[n]
    home = o.location.copy()
    o.animation_data_clear()
    for f, loc in [(1, home), (start, home), (start + MOVE, home + off),
                   (HOLD_END, home + off), (HOLD_END + BACK, home), (END, home)]:
        o.location = loc
        o.keyframe_insert("location", frame=f)   # smooth (Bezier) easing is Blender's default

# orbiting camera: an empty at the centre turns once while a camera looks at it
pivot = bpy.data.objects.new("Orbit_Pivot", None); scene.collection.objects.link(pivot)
anim = camera("Cam_Animation", (0, 1.85, 0.75), target=(0, 0, 0.02), lens=35)
anim.parent = pivot
# constant-speed spin: one keyframe per frame (works in Blender 4 and 5)
for f in range(1, END + 1):
    pivot.rotation_euler = (0, 0, math.radians(-45 + 360 * (f - 1) / (END - 1)))
    pivot.keyframe_insert("rotation_euler", index=2, frame=f)

if DO_ANIM:
    scene.camera = anim
    if hasattr(scene.render.image_settings, "media_type"):   # Blender 5.x
        scene.render.image_settings.media_type = 'VIDEO'
    scene.render.image_settings.file_format = 'FFMPEG'
    try:
        scene.render.ffmpeg.format = 'MPEG4'
        scene.render.ffmpeg.codec = 'H264'
        scene.render.ffmpeg.constant_rate_factor = 'HIGH'
    except Exception as e:
        print("Video settings left at Blender defaults:", e)
    scene.render.filepath = os.path.join(OUT_DIR, "5_exploded_view_")
    bpy.ops.render.render(animation=True)

scene.frame_set(1)
scene.camera = iso
print("Done. Files are in", OUT_DIR)
