# STEP 3 of 4: build the exploded-view animation (keyframes + orbiting camera).
# Run step 1 first. Nothing is rendered: press Space over the 3D view to preview it.

import bpy, math
from mathutils import Vector

scene = bpy.context.scene
parts = {o.name: o for o in scene.objects if o.type == 'MESH' and "home" in o}
if not parts:
    raise RuntimeError("Run 1_setup_scene.py first.")

# start clean if this script was run before
for n in ("Orbit_Pivot", "Cam_Animation"):
    if n in bpy.data.objects: bpy.data.objects.remove(bpy.data.objects[n], do_unlink=True)
for o in parts.values():
    o.animation_data_clear(); o.location = Vector(o["home"])
bpy.context.view_layer.update()

def centre(o):
    bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
    return sum(bb, Vector()) / 8

def radial(o, dist, dz=0.0):
    c = centre(o); v = Vector((c.x, c.y, 0))
    v = v.normalized() * dist if v.length > 1e-6 else Vector()
    return Vector((v.x, v.y, dz))

plan = {}   # name -> (exploded offset in metres, frame it starts moving)
for n, o in parts.items():
    if n.startswith("RimBand"):                 plan[n] = (Vector((0, 0, 0.14)), 20)
    elif n == "PanTilt_Camera":                 plan[n] = (Vector((0, 0, 0.46)), 30)
    elif n == "Dome_Shell":                     plan[n] = (Vector((0, 0, 0.38)), 30)
    elif n == "Dome_Flange":                    plan[n] = (Vector((0, 0, 0.33)), 30)
    elif n == "Neck":                           plan[n] = (Vector((0, 0, 0.28)), 34)
    elif n == "Electronics_Top_Cap":            plan[n] = (Vector((0, 0, 0.23)), 38)
    elif n == "Electronics_Tube":               plan[n] = (Vector((0, 0, 0.17)), 42)
    elif n == "Electronics_Base_Flange":        plan[n] = (Vector((0, 0, 0.10)), 46)
    elif n.startswith("Trim_Ballast"):          plan[n] = (Vector((0, 0, -0.40)), 30)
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
        axial = centre(o) - centre(t); axial.z = 0
        plan[n] = (radial(t, 0.18) + axial.normalized() * 0.07, 68)
    else:                                       plan[n] = (Vector((0, 0, 0)), 1)   # hub stays put

MOVE, HOLD_END, BACK = 30, 150, 60
END = HOLD_END + BACK + 30
scene.frame_start, scene.frame_end = 1, END

for n, o in parts.items():
    off, start = plan[n]; home = Vector(o["home"])
    for f, loc in [(1, home), (start, home), (start + MOVE, home + off),
                   (HOLD_END, home + off), (HOLD_END + BACK, home), (END, home)]:
        o.location = loc
        o.keyframe_insert("location", frame=f)

# orbiting camera
pivot = bpy.data.objects.new("Orbit_Pivot", None); scene.collection.objects.link(pivot)
d = bpy.data.cameras.new("Cam_Animation"); d.lens = 35; d.clip_end = 100
cam = bpy.data.objects.new("Cam_Animation", d); scene.collection.objects.link(cam)
cam.location = (0, 1.85, 0.75)
cam.rotation_euler = (Vector((0, 0, 0.02)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
cam.parent = pivot
for f in range(1, END + 1):          # one key per frame = steady spin (works in Blender 4 and 5)
    pivot.rotation_euler = (0, 0, math.radians(-45 + 360 * (f - 1) / (END - 1)))
    pivot.keyframe_insert("rotation_euler", index=2, frame=f)

scene.camera = cam
scene.frame_set(1)
print("Step 3 done: press Numpad 0 to look through Cam_Animation, then Space to play.")
