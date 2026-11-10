# STEP 4 of 4: render the exploded-view animation to MP4.
# Run steps 1 and 3 first. Blender looks frozen while it renders; that's normal.

import bpy, os

OUT_DIR = r"C:\Users\Adriza Banerji\Downloads\ORBIS6_renders"   # where the video goes
ENGINE  = "EEVEE"      # keep EEVEE for video; CYCLES can take hours
CYCLES_SAMPLES = 48

scene = bpy.context.scene
if "Cam_Animation" not in bpy.data.objects:
    raise RuntimeError("Run 3_build_animation.py first.")
os.makedirs(OUT_DIR, exist_ok=True)

if ENGINE == "CYCLES":
    scene.render.engine = 'CYCLES'; scene.cycles.samples = CYCLES_SAMPLES; scene.cycles.use_denoising = True
else:
    try: scene.render.engine = 'BLENDER_EEVEE_NEXT'
    except TypeError: scene.render.engine = 'BLENDER_EEVEE'

scene.camera = bpy.data.objects["Cam_Animation"]
img = scene.render.image_settings
if hasattr(img, "media_type"): img.media_type = 'VIDEO'      # Blender 5.x
img.file_format = 'FFMPEG'
try:
    scene.render.ffmpeg.format = 'MPEG4'
    scene.render.ffmpeg.codec = 'H264'
    scene.render.ffmpeg.constant_rate_factor = 'HIGH'
except Exception as e:
    print("Video settings left at Blender defaults:", e)
scene.render.filepath = os.path.join(OUT_DIR, "5_exploded_view_")
bpy.ops.render.render(animation=True)
print("Step 4 done: video saved in", OUT_DIR)
