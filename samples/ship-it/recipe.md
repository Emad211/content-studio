# Ship it — test piece (2026-10-27)
- 18 s, 1920x1080, 30 fps, H.264 + AAC, -14.2 LUFS. Final: `ship-it-final.mp4`.
- Style: isometric-system-flow + glass-3d-minimal. Palette #d4d6dc ground, #272b35/#3a4050 blocks, #ff5a14 accent (data only).
- Engine: HyperFrames 0.8.207 — Three.js 0.18x orthographic iso camera (hf-seek, pure function of t) + GSAP type. Source: `samples/ship-it/src/index.html` (audio not included).
- Type: Archivo Black 150px + IBM Plex Mono; titles per-word blur-in 0.28 s stagger 0.09, blur-out 0.22 s.
- Story: write → test (packet splits in 3 through gates) → build (frame press compacts it) → ship (rises through towers); camera follows, final pull-back reveals pipeline.
- Audio: ElevenLabs music_v2_5 18 s + 4 SFX (drop, tick x3, press, riser) placed on visible actions; loudnorm -14.
- Render: `hyperframes render --quality looks` 33 s on RTX 4060 (hardware WebGL).
- Fixes during QA: press plate hid the packet → frame with hole; raw mix -19 LUFS → loudnorm.
