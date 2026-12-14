# Isometric system flow
Source: measured ref `programming/v03`; complements skill `system-diagram-animation`.
## 1. Medium
Dark device blocks on a light grey isometric floor, connected by a thick orange "cable" along which data travels.
## 2. Palette (hex)
Greys #848485 #454a54 #bdbfc1 + ONE accent for the flow (orange) + small screen UIs in muted blue.
## 3. Colour logic
Accent = data/flow only.
## 4. Easing
Camera dolly `(0.4,0,0.2,1)` over the whole piece; packets linear along the path.
## 5. Timing (frames)
One continuous camera move 6–10 s; nodes light up 6–8 frames as the packet arrives.
## 6. Shot linking / transitions
No cuts — the camera travels the pipeline.
## 7. Texture
Soft AO shadows, rounded blocks.
## 8. Frame rate
24–30 fps.
## 9. Ban list
Perspective tilt, neon trails, labels without leader lines, code text on screens.
---
Stack: Three.js orthographic in HyperFrames, or Blender. Best for: programming/AI/system explainers.
