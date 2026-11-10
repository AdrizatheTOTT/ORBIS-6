# Blender renders and exploded-view animation

Tested with Blender 4.2 and 5.2. Open Blender, go to the **Scripting** tab, click **New**, paste a script and press **Alt+P** (or the ▶ button). Edit the path lines at the top of each script first (`GLB_PATH`, `OUT_DIR`).

| Script | What it does | Renders? |
| --- | --- | --- |
| `1_setup_scene.py` | Imports `cad/ORBIS-6_AUV.glb`, sets materials, lights and the four cameras | No |
| `2_render_stills.py` | Saves the isometric, top, front and side PNGs | Yes |
| `3_build_animation.py` | Adds the exploded-view keyframes and the orbiting camera (press Numpad 0, then Space to preview) | No |
| `4_render_animation.py` | Saves the exploded-view MP4 (240 frames, 24 fps) | Yes |
| `orbis6_all_in_one.py` | All four steps in one script | Yes |

Always run step 1 first; step 4 needs step 3. EEVEE is fast; set `ENGINE = "CYCLES"` for higher quality (much slower for the video).
