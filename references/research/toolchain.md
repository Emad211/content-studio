# Toolchain research: Claude Code as motion-graphics designer + video editor (Windows 11)

Researched 2026-10-27. Stars, licences and last-push dates come from `gh api repos/X/Y` run today. Versions come from `npm view` and the PyPI JSON API run today. Winget IDs were checked with `winget show`. Items marked (unverified) rest on prior knowledge or a single secondary source. Check a repo's README before installing.

## 0. This machine, and what it changes

| Fact | Value | Consequence |
|---|---|---|
| GPU | NVIDIA GeForce RTX 4060 Laptop, 8 GB VRAM, driver 581.29 (CUDA 13.0) | CUDA tools work. 8 GB is enough for faster-whisper large-v3 (fp16 or int8_float16), Demucs, F5-TTS and Real-ESRGAN with tiling. It is tight for Chatterbox TTS and SAM 2/3 large. |
| Disk | C: has only 32 GB free of 476 GB (94% used) | This is the real constraint. A CUDA PyTorch install is about 3 GB. Each Remotion project is about 1 GB of node_modules (HyperFrames' own benchmark says about 950 MB). Whisper/Demucs/rembg models add 1 to 3 GB each. Move caches to another drive if one exists: set `HF_HOME`, `TORCH_HOME`, `PLAYWRIGHT_BROWSERS_PATH`, and `npm config set cache`. |
| ffmpeg | 2025-11 full build | It already has `libvmaf`, `ssim`, `psnr`, `xfade`, `libplacebo`, `vidstab`, `libx265`, `libsvtav1`, `prores_ks`, `h264_nvenc`, `hevc_nvenc` and `av1_nvenc`. VMAF and SSIM QA need no extra install. |
| Already present | Node 24, npm, bun 1.4, pnpm, uv 0.13 (hermes), Docker, winget, mcporter, Playwright-core 1.62 (global), Python 3.8/3.10/3.11/3.12/3.13 | HyperFrames needs Node 22+, so Node 24 is fine. `uv` is installed, which `uvx`-based MCP servers need. |
| Not present | blender, tesseract, magick, sox, mpv, gallery-dl, kdenlive | Install below. |

Python layout recommendation: use one 3.12 venv for light tools and a separate 3.12 venv for the torch/CUDA stack (whisperx, demucs, beat_this, rembg-gpu). The two stacks pin conflicting versions. Use `py -3.13` only for `bpy`, which is pinned to 3.13. Kokoro (the `kokoro` package) is capped below 3.13, so it must stay on 3.12 or older.

```powershell
cd "<your-studio-folder>"
py -3.12 -m venv .venv-light      # opencv, librosa, imagehash, pinterest-dl, ...
py -3.12 -m venv .venv-gpu        # torch + whisperx + demucs + beat_this
```

---

## 1. GPU needs at a glance

| Tool | GPU? |
|---|---|
| HyperFrames, Remotion, Playwright frame capture | No. Headless Chromium falls back to CPU (SwiftShader). A GPU only speeds up WebGL/Three.js scenes. |
| Encoding: libx264 (CPU) vs h264_nvenc | libx264 is the deterministic choice. NVENC is faster but not guaranteed bit-identical across drivers. Use libx264 for finals, NVENC for drafts. |
| faster-whisper | Optional, 5 to 10x faster with CUDA. CPU int8 works. |
| WhisperX | Optional, but alignment and diarization are slow on CPU. |
| Demucs, beat_this | Optional. CPU works but is slow. |
| rembg, MediaPipe | Optional. CPU is fine for stills. `onnxruntime-gpu` helps for video. |
| Real-ESRGAN / RIFE via video2x | Needs a Vulkan GPU (the RTX 4060 works). CPU is impractical. |
| F5-TTS, Chatterbox | Strongly wants CUDA. |
| Kokoro (ONNX), Piper | No. They run real-time on CPU. |
| Blender Cycles | Wants GPU (OptiX/CUDA). EEVEE needs an OpenGL GPU. Headless `bpy` on CPU works for simple scenes. |
| Manim CE | No (Cairo renderer). ManimGL needs OpenGL. |
| RapidOCR, Tesseract, OpenCV, librosa, PySceneDetect, imagehash | No. |

---

## 2. Install now (ranked)

### Tier 1: essential

| # | Tool | Purpose | Install (Windows) | Licence | GPU | Stars / URL |
|---|---|---|---|---|---|---|
| 1 | HyperFrames 0.8.207 | HTML/CSS + GSAP/Lottie/Three.js/Anime.js/WAAPI to deterministic MP4. Built for agents. Ships a CLI (`init`, `lint`, `preview`, `render`), a Studio app, about 450 catalog blocks, 7 agent skills, Docker, Lambda and Cloud Run render paths, and a `/remotion-to-hyperframes` migration skill. The renderer seeks each frame in headless Chrome and encodes with ffmpeg, so the same input produces the same video. | `npm i -g hyperframes` then `claude plugin marketplace add heygen-com/hyperframes` and `claude plugin install hyperframes@hyperframes`. Or `npx hyperframes skills update`. Project: `npx hyperframes init my-video`, `npx hyperframes preview`, `npx hyperframes render`. | Apache-2.0 | No | 73,334 stars, pushed 2026-10-27. https://github.com/heygen-com/hyperframes, docs https://hyperframes.heygen.com (agent index at /llms.txt) |
| 2 | Remotion 4.0.539 | React/TypeScript video-as-code. The largest ecosystem: templates, Lambda, `@remotion/captions`, Mediabunny, Player. Use it when you want typed props, React charting, or the remocn/remotion-scenes component libraries. Already covered by the installed `ecc:remotion-video-creation` skill. | Per project: `npx create-video@latest`. Official skills: `npx skills add remotion-dev/skills` (or `claude plugin install remotion@remotion`, unverified). Components: `npx skills add Remocn/remocn --yes`. | Custom "Remotion License" (not OSI). See the section 2a terms. | No (CPU Chromium) | 67,975 stars, v4.0.539 released 2026-10-26. https://github.com/remotion-dev/remotion. Skills: remotion-dev/skills (5,759 stars, no licence file). Remocn: 1,649 stars, MIT. |
| 3 | GSAP 3.15.0 (+ all plugins: SplitText, MorphSVG, etc.) | The standard timeline engine. HyperFrames pauses and seeks GSAP timelines, which is what makes the render deterministic. | `npm i gsap` (HyperFrames also loads it from jsDelivr). | GSAP "Standard 'no charge' license" (Webflow, effective 2025-04-30). Free for commercial use, plugins included. The only prohibition is using it in tools that let users build visual, no-code animations that compete with Webflow. AI-generated GSAP code is explicitly allowed. | No | 29,790 stars (repo), https://gsap.com/community/standard-license/ |
| 4 | Playwright 1.64.1 (+ Chromium) | Frame screenshots, DOM/layout assertions, console error capture, and seek-and-snapshot of any HTML composition. This is how Claude "sees" a motion design before rendering. | `npm i -g playwright` then `npx playwright install chromium`. Python version: `py -3.12 -m pip install playwright` then `py -3.12 -m playwright install chromium`. | Apache-2.0 | No | 98,614 stars. https://github.com/microsoft/playwright |
| 5 | faster-whisper 1.2.1 | Speech to text with word timestamps. Drives captions, silence cuts and transcript-based editing. | `py -3.12 -m pip install faster-whisper`. For CUDA also `py -3.12 -m pip install nvidia-cublas-cu12 nvidia-cudnn-cu12`. On Windows you must add those DLL folders to the DLL search path (`os.add_dll_directory`). That DLL step is a known gotcha. | MIT | Optional (CUDA) | 26,194 stars. https://github.com/SYSTRAN/faster-whisper |
| 6 | ffmpeg-normalize 1.43.0 | EBU R128 loudness normalisation (wraps ffmpeg `loudnorm`, two-pass). Target -14 LUFS for web, -16 for podcasts. | `py -3.12 -m pip install ffmpeg-normalize` | MIT on PyPI (GitHub shows NOASSERTION) | No | 1,539 stars. https://github.com/slhck/ffmpeg-normalize |
| 7 | OpenCV (`opencv-python` 5.0.0.93) + imagehash 4.3.2 + scikit-image 0.26 + Pillow | The vision-QA kit: contact sheets, SSIM/PSNR, perceptual-hash loop checks (compare first and last frame, dHash distance), optical flow, face-aware crop. | `py -3.12 -m pip install opencv-python imagehash scikit-image pillow numpy` | Apache-2.0 / BSD-2 / BSD / HPND | No | OpenCV 91,332 stars; imagehash 3,883. https://github.com/JohannesBuchner/imagehash |
| 8 | RapidOCR 3.10.0 | OCR to verify on-screen text rendered correctly, not clipped or misspelled. It uses ONNX Runtime and avoids the Paddle framework, so it is far easier on Windows than PaddleOCR. | `py -3.12 -m pip install rapidocr onnxruntime` | Apache-2.0 | No | 8,338 stars. https://github.com/RapidAI/RapidOCR |
| 9 | PySceneDetect 0.7.2 | Cut detection and scene splits, used to analyse reference videos and to find shot boundaries. | `py -3.12 -m pip install scenedetect[opencv]` | BSD-3 | No | 5,297 stars. https://github.com/Breakthrough/PySceneDetect |
| 10 | librosa 1.0.0 | Beat, onset, tempo and spectral analysis. Cuts and motion hits land on beats. | `py -3.12 -m pip install librosa soundfile` (1.0.0 needs Python 3.12 or newer) | ISC | No | 8,711 stars. https://github.com/librosa/librosa |
| 11 | pinterest-dl 1.3.0 + gallery-dl 1.32.18 + yt-dlp (installed) | Reference gathering. pinterest-dl searches and downloads pins, boards and videos (API client by default, optional Playwright, cookies for private boards). gallery-dl covers Pinterest, Behance, Instagram, etc. yt-dlp covers Vimeo/YouTube. | `py -3.12 -m pip install pinterest-dl[all] gallery-dl`, then `pinterest-dl search "kinetic typography" -o refs -n 30` | Apache-2.0 / GPL-2.0 | No | pinterest-dl 212 stars; gallery-dl 20,252. https://github.com/sean1832/pinterest-dl, https://github.com/mikf/gallery-dl |

#### 2a. Remotion licence terms (read from LICENSE.md in the repo today)

- Free License: an individual, a for-profit organisation with up to 3 employees, a non-profit or not-for-profit, or someone evaluating Remotion who is not yet using it commercially.
- Free License is allowed for commercial use ("use the software non-commercially or commercially for the purpose of creating videos and images") and for modifying the software for your own use case.
- Not allowed: copying or modifying Remotion "for the purpose of selling, renting, licensing, relicensing, or sublicensing your own derivative of Remotion".
- Company License (paid, remotion.pro) is required for any other for-profit organisation.
- Remotion 5.0 changes: contractors will count toward team size, and the company license will be bound to new Terms and Conditions. Remotion 5.0 is not released yet; the latest is 4.0.539.
- npm lists the licence as "SEE LICENSE IN LICENSE.md". GitHub shows NOASSERTION. It is source-available, not open source.
- Practical risk: fine for you as an individual or small shop. If a client agency with more than 3 people runs your Remotion project in its own pipeline, that agency may need a company licence. HyperFrames (Apache-2.0) avoids this question, which is a real reason to make it the default.
- The official Remotion MCP has been shut down (docs page is titled "Remotion's Model Context Protocol (shut down)"). Use skills and the `.md` docs instead.

### Tier 2: strong

| # | Tool | Purpose | Install (Windows) | Licence | GPU | Stars / URL |
|---|---|---|---|---|---|---|
| 12 | PyTorch 2.14.1 (CUDA) | Base for whisperx, demucs, beat_this, F5-TTS, SAM 2. Install it first, in the GPU venv. | `.venv-gpu\Scripts\python -m pip install torch torchaudio --index-url https://download.pytorch.org/whl/cu128` (cu126, cu129 and cu130 indexes also exist and the driver supports CUDA 13.0) | BSD-3 | Yes | https://pytorch.org |
| 13 | WhisperX 3.8.6 | Word-level forced alignment (wav2vec2) on top of faster-whisper. Tighter karaoke or kinetic-type timing than plain Whisper. Needs Python 3.10 to 3.13. | `.venv-gpu\Scripts\python -m pip install whisperx` | BSD-2 | Optional | 24,870 stars. https://github.com/m-bain/whisperX |
| 14 | beat_this 1.1.0 | State-of-the-art beat and downbeat tracking (ISMIR 2024). Use it when librosa's beats drift on complex music. | `.venv-gpu\Scripts\python -m pip install beat-this` | MIT | Optional | 448 stars. https://github.com/CPJKU/beat_this |
| 15 | auto-editor 29.3.1 | Cut silence and dead air from footage. Exports to Premiere/Resolve/FCP timelines too. | `py -3.12 -m pip install auto-editor` | Unlicense | No | 5,635 stars. https://github.com/WyattBlue/auto-editor |
| 16 | Demucs 4.1.0 (adefossez maintained fork) | Stem separation: vocals, drums, bass, other. Use it for ducking, beat extraction from the drum stem, and clean-vocal captions. The original facebookresearch/demucs repo is archived. | `.venv-gpu\Scripts\python -m pip install demucs` | MIT | Optional | adefossez/demucs 3,454 stars. https://github.com/adefossez/demucs |
| 17 | Blender 5.2.3 + blender-mcp | Real 3D motion, product renders, camera moves, Cycles/EEVEE, headless rendering from the CLI, and Python scripting (`blender -b -P script.py`). | `winget install BlenderFoundation.Blender`. MCP: `claude mcp add blender -- uvx mcp-for-blender`, then `uvx mcp-for-blender install-addon`. Pure-Python option: `py -3.13 -m pip install bpy` (5.2.3 is pinned to Python 3.13 exactly). | GPL-3.0 (Blender), MIT (MCP server) | Cycles yes, EEVEE needs OpenGL | Blender 21,316 stars. ahujasid/blender-mcp 32,450 stars, pushed 2026-10-24. https://github.com/ahujasid/blender-mcp |
| 18 | Manim Community 0.22.0 | Math and explainer animation, 3Blue1Brown style. The `Yusuke710/manim-skill` pattern pairs it with Kokoro TTS. | `py -3.12 -m pip install manim`. Optional LaTeX for `MathTex`: `winget install MiKTeX.MiKTeX` | MIT | No | 41,903 stars. https://github.com/ManimCommunity/manim. ManimGL (`pip install manimgl`, 95,696 stars, MIT) is the 3b1b original and is OpenGL-based and more fiddly on Windows. |
| 19 | Three.js 0.186.1 | WebGL/3D scenes inside HyperFrames or Remotion (`@remotion/three`). | `npm i three` | MIT | Optional (WebGL falls back to CPU) | 117,013 stars. https://github.com/mrdoob/three.js |
| 20 | Lottie runtimes: lottie-web 5.13.0, @lottiefiles/dotlottie-web 0.81.0 | Play and render Lottie JSON. HyperFrames has a Lottie adapter. `diffusionstudio/lottie` (Text-to-Lottie skill, MIT, 5,632 stars) teaches Claude to write raw Lottie JSON. | `npm i lottie-web @lottiefiles/dotlottie-web`. Skill: `npx skills add diffusionstudio/lottie` | MIT | No | lottie-web 32,284 stars (last push 2025-09, stable). dotlottie-web 928. |
| 21 | Anime.js 4.5.0 | Lightweight timeline engine with seekable timelines (HyperFrames adapter exists). | `npm i animejs` | MIT | No | 73,909 stars. https://github.com/juliangarnier/anime |
| 22 | video2x 6.4.0 | Upscaling (Real-ESRGAN, Real-CUGAN) and frame interpolation (RIFE) through ncnn/Vulkan or libplacebo. It ships a Windows installer and zip. It replaces the stale standalone Real-ESRGAN and RIFE tools. | Download `video2x-windows-amd64.zip` from https://github.com/k4yt3x/video2x/releases. There is no winget package. | AGPL-3.0 (fine for local use) | Yes (Vulkan, works on the RTX 4060) | 22,427 stars. |
| 23 | rembg 2.0.86 | Background removal for stills and frame sequences (u2net, BiRefNet and others). For video, run frame by frame, then ffmpeg-composite. | `py -3.12 -m pip install "rembg[cpu,cli]"`. For GPU use `rembg[gpu,cli]`. | MIT | Optional | 25,197 stars. https://github.com/danielgatis/rembg |
| 24 | MediaPipe 1.1.1 | Face and pose detection for smart reframing (9:16 crops) and face-aware text placement. | `py -3.12 -m pip install mediapipe` | Apache-2.0 | No | 37,423 stars. https://github.com/google-ai-edge/mediapipe |
| 25 | OpenTimelineIO 0.18.1 | Export the edit as an interchange timeline (EDL, FCP XML; AAF and others via adapter plugins) for Premiere, Resolve and FCP. This is the "hand off to a human editor" path. | `py -3.12 -m pip install opentimelineio` | Apache-2.0 | No | 2,039 stars (repo is now AcademySoftwareFoundation/OpenTimelineIO). Which adapters ship in-box varies by version, so verify with `otioconvert --list-adapters` (unverified). |
| 26 | Kokoro TTS (kokoro-onnx 0.6.1, or `kokoro` 0.9.4) | Best small local TTS (82M params). `kokoro-onnx` is the easiest on Windows because it needs no torch and runs real-time on CPU. | `py -3.12 -m pip install kokoro-onnx soundfile`, then download the model and voices files from the project's releases. | MIT (kokoro-onnx) / Apache-2.0 (kokoro) | No | kokoro-onnx 2,817; kokoro 9,699 stars. https://github.com/thewh1teagle/kokoro-onnx |
| 27 | wcag-contrast-ratio 0.9 | Color-contrast checking for text against its background (WCAG ratio), applied to sampled frame regions. | `py -3.12 -m pip install wcag-contrast-ratio` | MIT | No | PyPI only. The math is 10 lines, so it can also be hand-rolled. |
| 28 | Docker (installed) | Render HyperFrames in its Docker image for cross-machine byte-stable output with pinned Chrome and fonts. | Already installed. See the rendering paths docs at hyperframes.heygen.com/deploy/overview.md. | n/a | Optional | n/a |
| 29 | Playwright MCP | Live browser control for inspecting compositions in a real page. Already available in this environment through the playwright plugin. | `claude mcp add playwright -- npx @playwright/mcp@latest` | Apache-2.0 | No | 38,684 stars. https://github.com/microsoft/playwright-mcp |

### Tier 3: optional

| # | Tool | Purpose | Install | Licence | GPU | Stars / URL |
|---|---|---|---|---|---|---|
| 30 | PyAV 19.0.2 | Frame-accurate decode and encode from Python without shelling out to ffmpeg. Needs Python 3.12 or newer. | `py -3.12 -m pip install av` | BSD-3 | No | 3,318 stars |
| 31 | MoviePy 2.2.1 | High-level Python editing. Slow, but handy for quick compositing and text. | `py -3.12 -m pip install moviepy` | MIT | No | 15,047 stars |
| 32 | Tesseract 5.4 | Second-opinion OCR. | `winget install UB-Mannheim.TesseractOCR`, then `py -3.12 -m pip install pytesseract` | Apache-2.0 | No | 77,183 stars (UB-Mannheim build: 4,665) |
| 33 | PaddleOCR 3.7.0 | Higher-accuracy OCR for stylised text. Heavy install (needs paddlepaddle). | `py -3.12 -m pip install paddleocr paddlepaddle` | Apache-2.0 | Optional | 91,744 stars |
| 34 | Motion 14.6.0 (ex Framer Motion) | UI-style spring animation in React and Remotion compositions. | `npm i motion` | MIT | No | 34,575 stars |
| 35 | PixiJS 8.22.0 | 2D WebGL particles and shaders. | `npm i pixi.js` | MIT | Optional | 48,542 stars |
| 36 | p5.js 2.3.4 | Generative art sketches. Use `noLoop()` and seed `randomSeed()` for determinism. | `npm i p5` | LGPL-2.1 | No | 24,218 stars |
| 37 | Kdenlive 26.08.2 + MLT 7.42 (`melt`) | A full NLE with an XML project format, usable headless through `melt`. Useful if a human wants to finish an edit in a GUI. | `winget install KDE.Kdenlive` | GPL-3.0 / LGPL-2.1 | Optional | Kdenlive 5,939 stars; MLT 1,869 |
| 38 | Inkscape 1.4.4, ImageMagick 7.1.2 | SVG authoring and batch image ops. | `winget install Inkscape.Inkscape` and `winget install ImageMagick.ImageMagick` | GPL-2.0 / ImageMagick | No | ImageMagick 17,746 stars |
| 39 | F5-TTS 1.1.22, Chatterbox 0.1.7 | Voice cloning and more expressive TTS. Both want CUDA, and Chatterbox is tight in 8 GB. | `.venv-gpu\Scripts\python -m pip install f5-tts` or `chatterbox-tts` | MIT | Yes | F5-TTS 15,462; Chatterbox 27,306 stars |
| 40 | SAM 2 (1.1.0) | Video object segmentation and masks. It can be better than rembg for tracking one subject across a clip. | `.venv-gpu\Scripts\python -m pip install sam2` | Apache-2.0 | Yes | 20,064 stars |
| 41 | Mediabunny | WebCodecs-based muxing and demuxing in the browser or Node. Remotion already uses it. | `npm i mediabunny` | MPL-2.0 | No | 7,385 stars |
| 42 | KyaniteLabs/kinocut | Guardrailed ffmpeg MCP server (trim, caption, repurpose, quality gates, HyperFrames hooks). | `claude mcp add kinocut -- uvx kinocut` | Apache-2.0 | No | 222 stars. Claude can already call ffmpeg directly, so this adds guardrails rather than capability. |

### Audio sources (SFX and music)

| Source | Notes |
|---|---|
| Freesound API | Free API token (apply at freesound.org/apiv2/apply). Search and preview downloads use the token. Original-quality downloads need OAuth2. Per-sound Creative Commons licences vary (CC0, CC-BY, CC-BY-NC). Filter on `license:"Creative Commons 0"` or CC-BY, and record attribution. Use plain `requests`. |
| Music | Pixabay Music (own licence, no attribution), Free Music Archive (per-track CC), Incompetech / Kevin MacLeod (CC-BY 4.0), freepd.com (CC0), YouTube Audio Library, Sonniss GDC audio bundles (royalty-free SFX). Licences are from prior knowledge (unverified). Check each track's licence and log it in the project. |
| Generated | Kokoro or F5-TTS for voiceover. For ambient beds, loop CC0 stems and use ffmpeg `afade`/`acrossfade`. |

---

## 3. Don't bother

| Tool | Reason |
|---|---|
| timecut / timesnap | Stale. Last pushes 2023-07 and 2024-01, and they rely on a virtual-time hack. HyperFrames and Remotion supersede them. |
| ccapture.js | Real-time browser canvas capture. Not deterministic and it drops frames. |
| Puppeteer for frame capture | Works, but HyperFrames and Remotion already drive Chrome, and Playwright is the better general tool for QA. Chrome's `beginFrame` deterministic capture is Linux-only, so on Windows the seek model is the way. |
| Theatre.js | No push since 2024-08-14. The editor is a runtime UI, not agent-friendly. |
| Motion Canvas / Revideo | Both maintained but slow (pushes 2026-07). Revideo has 4,148 stars and Motion Canvas 19,502. Generator-style API is elegant but the ecosystem is small next to HyperFrames and Remotion. Revideo adds a headless render API, but HyperFrames covers that. |
| Rive | Runtime is MIT, but authoring needs Rive's proprietary editor and a binary `.riv`. Not code-first, so Claude cannot author it. |
| python-lottie (`lottie`) | AGPL-3.0. Only worth it for SVG-to-Lottie conversion. Prefer hand-written Lottie JSON through the diffusionstudio skill. |
| stable-ts | Repo is archived. Use faster-whisper or WhisperX. |
| whisper.cpp | Active (54,695 stars) but the latest release v1.9.5 has no prebuilt Windows assets. You would have to build it. faster-whisper does the same job with CUDA. |
| openai-whisper | Slower than faster-whisper. |
| madmom | Models are CC BY-NC-SA (non-commercial), the repo is stale, and it builds poorly on Python 3.12 / Windows. Use beat_this or librosa. |
| RobustVideoMatting | GPL-3.0 and last push 2024-04. Use rembg, backgroundremover (MIT, 8,131 stars, has video mode) or SAM 2. |
| Real-ESRGAN repo / `realesrgan` pip, rife-ncnn-vulkan | Both stale (2024). video2x bundles maintained equivalents. Practical-RIFE (MIT, 1,030 stars) is the torch option if you need RIFE alone. |
| Natron | Last release v2.5.0 was 2022-11. |
| DaVinci Resolve (free) scripting | Blackmagic gates external scripting to Studio (paid). `samuelgursky/davinci-resolve-mcp` (3,786 stars, MIT) has a workaround for free, but its README says the Windows paths are not verified. Export via OpenTimelineIO instead. |
| After Effects MCP servers (Dakkshin/after-effects-mcp, 804 stars) | Requires paid After Effects. Not part of an open-source chain. |
| VapourSynth 81 | Powerful but heavy, no winget package, and ffmpeg filters cover the same ground. |
| essentia (AGPL), pedalboard (GPL) | Licence friction for little gain over librosa and ffmpeg filters. |
| Generic ffmpeg MCP servers (video-creator/ffmpeg-mcp 153 stars, egoist 122, etc.) | Claude runs ffmpeg directly via Bash. The wrappers only limit what it can do. |
| Pinterest MCP servers | All tiny (clugtu 8, what-name 7, Nuu-maan 5, collactivelabs 36 stars). They mostly wrap the official API, which needs app approval. Use `pinterest-dl`. |
| Lottie MCP | The only repo found was a Cloudflare Worker with 0 stars. No real server exists. |
| Remotion MCP | Shut down by the vendor. |
| MoviePy / PyAV for the core pipeline | Fine as helpers, but the render engines already handle composition and encoding. |

---

## 4. MCP servers worth adding

Add these with `claude mcp add ... --scope user` if you want them in every project.

| Server | Why | Command | Stars / licence |
|---|---|---|---|
| Blender MCP | Claude drives Blender: create objects and materials, run Blender Python, take viewport screenshots. | `claude mcp add blender -- uvx mcp-for-blender` then `uvx mcp-for-blender install-addon`, and enable the add-on inside Blender (the package was formerly `blender-mcp`, and the old `uvx blender-mcp` still works) | 32,450 / MIT. https://github.com/ahujasid/blender-mcp |
| Figma (official, remote) | Read design tokens, components, frames; generate code from frames; write back to the canvas. Feeds brand systems into video work. | `claude mcp add --transport http figma https://mcp.figma.com/mcp`, or `claude plugin install figma@claude-plugins-official`, then authenticate via `/plugin` | Official Figma. Docs: https://developers.figma.com/docs/figma-mcp-server/ |
| Playwright MCP | Look at HTML compositions in a live browser. | `claude mcp add playwright -- npx @playwright/mcp@latest` | 38,684 / Apache-2.0 |
| Context7 | Current docs for Remotion, GSAP, Three.js, etc. | Already installed as a plugin here. | n/a |
| Kinocut (optional) | Guardrailed ffmpeg and quality gates. | `claude mcp add kinocut -- uvx kinocut` | 222 / Apache-2.0 |
| DaVinci Resolve MCP (only with Resolve Studio) | Drive Resolve through the official scripting API. | `npx` launcher; see the repo README. | 3,786 / MIT. https://github.com/samuelgursky/davinci-resolve-mcp |

Not found (searched today): a real lottie MCP, a real remotion MCP (vendor shut it down), a trustworthy pinterest MCP. The HyperFrames docs mention a hosted MCP connector for chat clients (hyperframes.heygen.com/guides/mcp.md), but the local CLI plus skills is the better route for Claude Code.

---

## 5. Pinterest and reference tooling

- Pinterest API v5 needs authentication. You register an app, log in as a business account, and submit a request for Trial access, which Pinterest reviews. After approval you get OAuth2 and can generate test tokens that expire in 24 hours and work on certain endpoints, plus a sandbox. Broader access needs a further review. It is aimed at managing your own pins and boards and ads, not bulk reference research.
- `pinterest-dl` is the pragmatic route: its API client needs no key, and it supports search, boards, pins, sections and videos (MP4 with ffmpeg). Private boards need browser cookies (`pinterest-dl login --from-browser`). Use it read-only for personal reference, and note that scraping may conflict with Pinterest's terms of service.
- The `references/research/pinterest-test/` folder already contains earlier download tests with `dl1`, `dl2`, `gdl` and `analyze_ref.py`. Reuse that work rather than starting over.
- Analysis loop for references: yt-dlp or pinterest-dl, then PySceneDetect for cut rhythm, then ffmpeg `tile` for a contact sheet, then a color palette via OpenCV k-means.

---

## 6. How Claude "sees" and verifies video

| Check | Tool | One-liner |
|---|---|---|
| Contact sheet | ffmpeg | `ffmpeg -i in.mp4 -vf "fps=2,scale=320:-1,tile=6x4" -frames:v 1 sheet.png` (there is also `tools/contact_sheet.py` in this repo) |
| Single frame at time t | ffmpeg | `ffmpeg -ss 3.5 -i in.mp4 -frames:v 1 f.png` |
| Compare two renders | ffmpeg | `ffmpeg -i a.mp4 -i b.mp4 -lavfi ssim -f null -` (also `psnr`) |
| Perceptual quality vs reference | ffmpeg libvmaf | `ffmpeg -i dist.mp4 -i ref.mp4 -lavfi libvmaf=n_threads=8 -f null -` |
| Seamless loop | imagehash | dHash of first and last frame; the Hamming distance should be near 0 |
| Text on screen | RapidOCR | OCR sampled frames and compare to the intended copy |
| Contrast | wcag-contrast-ratio | Sample the text colour and the local background; aim for at least 4.5:1 (3:1 for large type) |
| Loudness | ffmpeg-normalize or `ffmpeg -af ebur128` | Check integrated LUFS and true peak |
| Cut rhythm | PySceneDetect | List shot lengths |
| Layout and DOM | Playwright | Seek the composition and assert bounding boxes; screenshot per timestamp |
| HyperFrames built-ins | `npx hyperframes lint` (lint rules enforce the determinism contract); the CLI skill also lists commands to check a project and look at frames, so run `npx hyperframes --help` for exact names (unverified) | Catches non-seekable animation before render |

---

## 7. Determinism checklist

1. Animations must be seek-driven (a paused GSAP timeline, a frame number, CSS or WAAPI seeking) and never `Date.now`, `requestAnimationFrame`, unseeded `Math.random`, or mid-render fetches. This is HyperFrames' stated contract.
2. Fix `fps`, width and height before frame 0, and bundle fonts and assets locally.
3. Encode finals with CPU `libx264` (or `libx265`/`prores_ks`) with fixed settings. Treat NVENC as draft quality.
4. Pin versions with a lockfile (`package-lock.json`, `pip freeze`). For stronger guarantees, render in Docker.
5. Hash outputs (`ffmpeg -i out.mp4 -f framemd5 -`) to prove two renders are identical.
6. Seed all random sources (p5 `randomSeed`, Python `random.seed`, Blender seed).

---

## 8. One-shot setup (copy and paste, in order)

```powershell
# Node side
npm i -g hyperframes playwright
npx playwright install chromium
claude plugin marketplace add heygen-com/hyperframes
claude plugin install hyperframes@hyperframes
npx skills add remotion-dev/skills

# Light Python venv
cd "<your-studio-folder>"
py -3.12 -m venv .venv-light
.venv-light\Scripts\python -m pip install -U pip
.venv-light\Scripts\python -m pip install faster-whisper ffmpeg-normalize opencv-python imagehash scikit-image pillow numpy `
  rapidocr onnxruntime "scenedetect[opencv]" librosa soundfile auto-editor pinterest-dl gallery-dl `
  mediapipe opentimelineio wcag-contrast-ratio kokoro-onnx manim "rembg[cpu,cli]"

# GPU venv (needs about 6 GB free)
py -3.12 -m venv .venv-gpu
.venv-gpu\Scripts\python -m pip install torch torchaudio --index-url https://download.pytorch.org/whl/cu128
.venv-gpu\Scripts\python -m pip install whisperx demucs beat-this

# Apps
winget install BlenderFoundation.Blender
winget install MiKTeX.MiKTeX            # only if you will use Manim MathTex
claude mcp add blender -- uvx mcp-for-blender
claude mcp add --transport http figma https://mcp.figma.com/mcp
```

Install tier 2 and 3 items on demand. With 32 GB free, avoid installing the GPU venv, MiKTeX and Blender at once without first checking space.
