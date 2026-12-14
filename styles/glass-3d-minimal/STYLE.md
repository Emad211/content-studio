# Glass 3D minimal
Source: measured ref `programming/v09` (Klein blue glass cubes), `programming/v03` (isometric pipeline).
## 1. Medium
Soft-lit 3D objects (glass/matte cubes, devices) on a light grey stage; grotesk type left-aligned.
## 2. Palette (hex)
One strong hue (ref Klein blue #1e2c8b → #6675ad) + light greys #c1c5d5 #d9d7dd #e8e6ea; or greys + one orange cable.
## 3. Colour logic
The hue lives only in the hero object (and one full-bleed shot for punctuation).
## 4. Easing
Camera `(0.4,0,0.2,1)` slow pushes; objects settle with weight (≤5 % overshoot).
## 5. Timing (frames)
Shots 2–2.5 s (measured median 2.2 s) or one long 8 s camera move.
## 6. Shot linking / transitions
Light/shadow sweep reveals; match cut on the cube shape.
## 7. Texture
Real light: soft key + fill, contact shadows, light caustics through glass. No bloom.
## 8. Frame rate
30 fps (24 cinematic).
## 9. Ban list
Neon glow, chrome everything, floating objects without shadows, dark gradient backgrounds.
---
Stack: Blender (blender-mcp) renders → HyperFrames for type/compositing. Best for: product launches, brand intros.
