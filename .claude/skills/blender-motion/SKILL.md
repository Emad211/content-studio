---
name: blender-motion
description: "Make 3D motion with Blender 5.2 LTS headless (no GUI): scenes written as Python, rendered to PNG frames with EEVEE on the GPU, encoded with ffmpeg, then composited into HyperFrames or the edit. Use for product shots, isometric systems, glass/matte objects, camera moves, transparent 3D overlays, or any request that needs real 3D light and depth that CSS/Three.js cannot give. Includes the verified command line, a working template, API gotchas and the QA loop."
---

# Blender motion (headless, scripted, deterministic)

Blender: `$STUDIO_TOOLBOX\blender\blender.exe` (5.2.3 LTS, portable). Template that is **verified to render**: `tools/blender_scene_template.py`
(isometric pipeline, ink/orange look; 24 frames @ 960x540 took 14 s on the RTX 4060 including start-up).

## 1. Facts verified on this machine (do not re-discover)
- Render engines available: **only `BLENDER_EEVEE`**. Never write `BLENDER_EEVEE_NEXT` or `CYCLES` (they fail). Read the enum if unsure:
  `[i.identifier for i in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items]`.
- Image formats: PNG, JPEG, OPEN_EXR, WEBP, ... There is **no FFMPEG movie format** in `image_settings` here → always render **PNG frames, then ffmpeg**.
- GUI is not needed: `blender.exe -b --factory-startup -P script.py -- <your args>`. Your args come after `--` (`sys.argv[sys.argv.index("--")+1:]`).
- Use absolute paths with forward slashes (`$STUDIO_TOOLBOX/...`) for `--out`; `//` means "next to the .blend" (there is none).
- `Standard` view transform keeps your hex colours honest. In Standard view a sun of 3.2 + world strength 1.0 **blows out** to white; use **world 0.4 (fill) + one sun ≈ 2.0, angle ≈ 8° (soft shadow)**. Linear ground (0.62,0.64,0.68) reads as a calm light grey.

## 2. The loop (same gates as every studio job)
1. Copy the template to `projects/<slug>/blender_scene.py`; edit only the SCENE block (objects, materials, keyframes, camera, light).
2. Test render **one or two frames small**: `--frames 2 --size 640x360 --samples 16` → look at the PNG (read the image file) → fix.
3. Full render (e.g. `--frames 120 --size 1920x1080 --samples 32`), then:
   `ffmpeg -framerate 24 -i frames/f_%04d.png -c:v libx264 -pix_fmt yuv420p -crf 16 blender.mp4`
4. Contact sheet: `py -3.12 tools/contact_sheet.py blender.mp4 --every 0.5` → check: hero visible, nothing clipped, colours = palette, motion eased.
5. Put it in the film: as a `<video>` clip in the HyperFrames composition (`hyperframes` skill: video clips need `muted` or `data-has-audio`), or as the background plate behind a matted speaker (`creator-edit` → `tools/bg_replace_rvm.py --bg-video blender.mp4`).

## 3. Writing scenes (rules that prevent 90 % of errors)
- Start with `bpy.ops.wm.read_factory_settings(use_empty=True)`; build everything in code; no randomness without a seed (`random.seed(7)`).
- Materials: create with `use_nodes=True`, set inputs on the node found **by type** (`next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")`), colour via `inputs["Base Color"]`, `Roughness`, `Metallic`, `Emission Color/Strength`. `material.diffuse_color` only affects the viewport.
- Style: matte or semi-gloss (roughness 0.4–0.7), bevel every box (0.03–0.05) so edges catch light, one accent colour used for data/flow only, soft ground, contact shadows from the sun. No glow, no bloom, no chrome (see `rules/ban-list.md`).
- Animation = keyframes (`obj.keyframe_insert("location", frame=n)`), Bezier ease by default; arrivals decelerate, exits accelerate; a held pose is a tool. Durations in frames = seconds × FPS (24 for cinematic, 30 for social).
- Camera: orthographic isometric = pitch 35.264°, yaw 45° (place at `target + (d, -d, d·0.8165)` and track `-Z/Y`); ortho_scale 12–16 for a 3-node pipeline. Perspective: focal 50–85 mm, shallow depth of field only on one hero.
- Camera moves: keyframe the camera location/ortho_scale; 3–5 s per move, ease in-out; never rotate through the subject.
- Look up enums by reading them, never from memory; wrap risky assignments in `try/except TypeError` (its message lists valid values).

## 4. Variants
- **Transparent 3D overlay** (object over footage): `sc.render.film_transparent = True; sc.render.image_settings.color_mode = "RGBA"` → PNG frames → `ffmpeg -framerate 24 -i f_%04d.png -c:v prores_ks -profile:v 4444 -pix_fmt yuva444p10le overlay.mov` and composite with ffmpeg `overlay` (or alpha WebM `-c:v libvpx-vp9 -pix_fmt yuva420p` for browsers).
- **Speed/quality**: samples 16 for tests, 32–64 finals; resolution 50 % while iterating (`resolution_percentage`). Use the GPU (EEVEE does by default).
- **Imported assets**: only royalty-free (Poly Haven etc.); size them with `obj.dimensions`, put them on z=0.
- **Interactive** (Claude Code only): the `blender` MCP server drives a live Blender (`get_scene_info`, `execute_blender_code`, `look`); headless scripts above are the default for deterministic work and for DSH.

## 5. When something fails
`Traceback` in the Blender output → read the last 6 lines, fix the one call, re-run with `--frames 2`. Black/empty frames → camera has no target in view or `sc.camera` unset. Washed-out → lights too strong (section 1). Very slow → samples too high or 4K; test small first. Never claim "rendered" without `ls frames | wc -l` and a looked-at frame.
