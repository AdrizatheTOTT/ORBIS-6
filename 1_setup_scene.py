# STEP 1 of 4: import ORBIS-6 and set up materials, lights and cameras.
# Run this first. It does NOT render anything.
# Blender: Scripting tab > New > paste > click the play button.

import bpy, math, os
from mathutils import Vector

GLB_PATH = r"C:\Users\Adriza Banerji\Downloads\ORBIS-6_AUV.glb"   # where the .glb is

if not os.path.isfile(GLB_PATH):
    raise FileNotFoundError("Can't find the model at " + GLB_PATH)
scene = bpy.context.scene

# clear the scene (removes the default cube, camera and light)
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)
bpy.ops.import_scene.gltf(filepath=GLB_PATH)

parts = [o for o in scene.objects if o.type == 'MESH']
for o in parts:                       # detach from the imported root so parts move in metres
    mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw
    o["home"] = list(o.location)      # remembered assembled position (used by step 3)
for o in [o for o in scene.objects if o.type == 'EMPTY']:
    bpy.data.objects.remove(o, do_unlink=True)

# materials
def tune(o, metallic=None, rough=None, alpha=None, emit=None):
    for slot in o.material_slots:
        m = slot.material
        b = m.node_tree.nodes.get("Principled BSDF") if (m and m.node_tree) else None
        if not b:
            continue
        if metallic is not None: b.inputs["Metallic"].default_value = metallic
        if rough is not None:    b.inputs["Roughness"].default_value = rough
        if alpha is not None:
            b.inputs["Alpha"].default_value = alpha
            if hasattr(m, "surface_render_method"): m.surface_render_method = 'BLENDED'
            if hasattr(m, "blend_method"): m.blend_method = 'BLEND'
        if emit is not None:
            key = "Emission Color" if "Emission Color" in b.inputs else "Emission"
            b.inputs[key].default_value = emit
            b.inputs["Emission Strength"].default_value = 3.0

for o in parts:
    n = o.name
    if n.startswith(("Hub", "Electronics_Base", "Electronics_Top", "Neck", "Dome_Flange",
                     "Battery_Cup", "Battery_Cap", "DownCam_Cap")):
        tune(o, metallic=0.85, rough=0.3)
    elif n.startswith(("Electronics_Tube", "Dome_Shell", "DownCam_Tube", "DownCam_Window", "RimBand_Bumper")):
        tune(o, metallic=0.0, rough=0.05, alpha=0.25)
    elif n.startswith("Disc_Sector"):
        tune(o, rough=0.45, alpha=0.9)
    elif n.startswith("RimBand_LED"):
        tune(o, emit=(1.0, 0.75, 0.2, 1.0))
    elif n.startswith(("Vertical_Thruster", "Tangential_Thruster")):
        tune(o, metallic=0.2, rough=0.4)

# background and lights
world = scene.world or bpy.data.worlds.new("World")
scene.world = world
world.use_nodes = True
world.node_tree.nodes["Background"].inputs[0].default_value = (0.86, 0.9, 0.92, 1)
world.node_tree.nodes["Background"].inputs[1].default_value = 0.6

def aim(o, target):
    o.rotation_euler = (Vector(target) - o.location).to_track_quat('-Z', 'Y').to_euler()

def area(name, loc, size, power, color=(1, 1, 1)):
    d = bpy.data.lights.new(name, 'AREA'); d.size = size; d.energy = power; d.color = color
    o = bpy.data.objects.new(name, d); scene.collection.objects.link(o)
    o.location = loc; aim(o, (0, 0, 0))
area("Key",  (1.6, -1.2, 1.8), 1.5, 400)
area("Fill", (-1.8, -0.6, 0.8), 2.0, 150, (0.85, 0.92, 1.0))
area("Rim",  (0.0, 2.0, 1.4), 1.2, 250)

# cameras for the four required views (front of the vehicle is +Y, up is +Z)
def camera(name, loc, target=(0, 0, 0), ortho=None, lens=50):
    d = bpy.data.cameras.new(name)
    if ortho: d.type = 'ORTHO'; d.ortho_scale = ortho
    else: d.lens = lens
    d.clip_end = 100
    o = bpy.data.objects.new(name, d); scene.collection.objects.link(o)
    o.location = loc; aim(o, target)
    return o

iso   = camera("Cam_Isometric", (-1.25, 1.25, 1.02), target=(0, 0, -0.02), ortho=0.95)
top   = camera("Cam_Top",   (0, 0, 3), ortho=1.05); top.rotation_euler = (0, 0, 0)
front = camera("Cam_Front", (0, 3, 0.014), target=(0, 0, 0.014), ortho=0.7)
side  = camera("Cam_Side",  (3, 0, 0.014), target=(0, 0, 0.014), ortho=0.7)
scene.camera = iso

# render basics
scene.render.resolution_x, scene.render.resolution_y = 1920, 1080
scene.render.fps = 24
try:
    scene.render.engine = 'BLENDER_EEVEE_NEXT'
except TypeError:
    scene.render.engine = 'BLENDER_EEVEE'
names = [v.identifier for v in scene.view_settings.bl_rna.properties['view_transform'].enum_items]
scene.view_settings.view_transform = 'AgX' if 'AgX' in names else 'Filmic'
print("Step 1 done: ORBIS-6 is set up. Press Home over the 3D view, then Z > Material Preview.")
