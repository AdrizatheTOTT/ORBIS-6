# STEP 2 of 4: render the isometric, top, front and side views as PNGs.
# Run step 1 first.

import bpy, os

OUT_DIR = r"C:\Users\Adriza Banerji\Downloads\ORBIS6_renders"   # where the PNGs go
ENGINE  = "EEVEE"      # "EEVEE" is fast; "CYCLES" looks better but is slower
CYCLES_SAMPLES = 96

scene = bpy.context.scene
if "Cam_Isometric" not in bpy.data.objects:
    raise RuntimeError("Run 1_setup_scene.py first.")
os.makedirs(OUT_DIR, exist_ok=True)

if ENGINE == "CYCLES":
    scene.render.engine = 'CYCLES'; scene.cycles.samples = CYCLES_SAMPLES; scene.cycles.use_denoising = True
else:
    try: scene.render.engine = 'BLENDER_EEVEE_NEXT'
    except TypeError: scene.render.engine = 'BLENDER_EEVEE'

img = scene.render.image_settings
if hasattr(img, "media_type"): img.media_type = 'IMAGE'      # Blender 5.x
img.file_format = 'PNG'
scene.frame_set(1)                                            # assembled pose

for cam, fname in [("Cam_Isometric", "1_isometric"), ("Cam_Top", "2_top"),
                   ("Cam_Front", "3_front"), ("Cam_Side", "4_side")]:
    scene.camera = bpy.data.objects[cam]
    scene.render.filepath = os.path.join(OUT_DIR, fname + ".png")
    bpy.ops.render.render(write_still=True)
scene.camera = bpy.data.objects["Cam_Isometric"]
print("Step 2 done: four PNGs saved in", OUT_DIR)
