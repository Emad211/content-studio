# Tools catalog (from research 2026-10-27)

✅ Verified 2026-10-27 via GitHub API — full table: `references/research/repo-verification.md`.
All 28 repos exist. Corrections to the original research:
- HyperFrames = `heygen-com/hyperframes` (73k★, Apache-2.0, has a Claude Code plugin + Windows docs) — biggest of all.
- Remotion 68k★ (custom licence; company licence above small-team size). Use `remotion-dev/skills` (5.8k★) — `remotion-dev/claude-code-plugin` is internal/undocumented.
- Remocn has ~180 components (not 394); Studio is `remocn.studio` (macOS app), `studio.remocn.dev` 404s.
- "17 styles" only on the awesomeclaude.ai page; Diffusion Studio lists 7 inspection commands (not 9).
- No official Anthropic "Claude Motion" feature exists.
- macOS-only / no-licence: Claude-Editor, chrislema/videoeditor, krusemedia, ElSalvatore → borrow ideas, not code.
- Windows-friendly: HyperFrames, Remotion, Diffusion Studio editor (x64 build), Melvynx skills, hermes-agent manim-video.
The ☐ column below is from the first draft; trust the verification file.

| Status | Tool | Stack | Best for | Standout | Licence | Install (as reported) |
|---|---|---|---|---|---|---|
| ☐ | Claude Video 2.0 — `ItsssssJack/claude-video-2` | Canvas, JS, Python, FFmpeg (+Higgsfield) | Studio teasers, motion + real footage / AI clips | Local gallery of 21 styles with "With media" toggle; 3 stills before render; pacing + pixel-loop checks; Higgsfield credit estimate before generating | Free | copy to `~/.claude/skills/claude-video-studio/`, run `scripts/gallery.py` |
| ☐ | AwesomeClaude Motion Skill — awesomeclaude.ai/claude-motion-graphics | Canvas 2D, SVG, GSAP, Three.js, p5.js, WebGL | Pure-code motion with exact frame control | 17 rule-based styles, virtual clock, contact sheet before render, Prompt Builder | Free SKILL.md | download to `.claude/skills/motion-graphics/SKILL.md` |
| ☐ | Remotion plugin + skills — `remotion-dev/claude-code-plugin`, `remotion-dev/skills` | React, TS, Node, WebMCP | Programmatic video, maps, SaaS | 12 skills (create, best-practices, markup, captions, maps, saas, interactivity, studio, render, docs, upgrade, multimedia/Mediabunny); docs available as `.md` (append `.md` or `Accept: text/markdown`); WebMCP controls Studio; Lambda render | Free for individuals/small teams; company licence otherwise | `claude plugin install remotion@remotion` or `npx skills add remotion-dev/skills` |
| ☐ | Remocn + Remocn Studio — `Remocn/remocn`, remocn.dev | React, Remotion, shadcn CLI, Tailwind | Product demos, UI simulation, modern motion design | 394 copy-in components (remocn + remocn-ui), frame-driven (no useState); live catalog `https://remocn.dev/llms-components.txt`; 6-beat composition; `design_check`; Studio: click element → `[Element #1]` in chat, snapshot box | MIT (Remotion rules apply) | `npx skills add Remocn/remocn --yes` or `/plugin install remocn --marketplace Remocn/remocn`; components: `npx shadcn@latest add @remocn/<component>` |
| ☐ | Remotion Scenes — `lifeprompt-team/remotion-scenes` | React 18+, Remotion 4+ | After-Effects-like ready scenes | 201 scenes; shared helpers `C` (colour), `EASE`, `lerp`; live demo | MIT | `npx degit lifeprompt-team/remotion-scenes my-video` |
| ☐ | Remotion Cinematic — `codeverbojan/remotion-cinematic` | React 19, Remotion 4, TS 5.9, Zod | Cinematic SaaS demos | CameraRig (keyframes reference scene names), AutoZoom on element ID, ScenePush, geometry-aware cursor (CursorPathOverlay/Editor), screenshot-to-descriptor (screenshot/Figma → JSON UI) | Open source, has `.claude/CLAUDE.md` | clone and open in Claude Code |
| ☐ | Vanta — `itsjwill/vanta` | Remotion, GSAP, Anime.js, Motion, Mo.js, tsparticles, wavesurfer | Free replacement for Remotion Pro paid add-ons | Visual timeline editor (DesignCombo, Twick), imgly background removal, audio-reactive graphics, 100+ transitions | Free | `npx remotion render …` |
| ☐ | Diffusion Studio Editor — `diffusionstudio/editor` | SolidJS, WebCodecs, ECS, MCP | Two-way editor (code ↔ canvas) | Auto-registers MCP in Claude Code; bi-directional sync via node ids; 9 perception tools: probe, grab, filmstrip, capture, waveform, transcribe, listen, check, fonts | MPL-2.0 | install desktop app (macOS/Windows) |
| ☐ | Text-to-Lottie — `diffusionstudio/lottie` | SolidJS, Lottie JSON, CanvasKit | Logo motion, animated charts for web/app | Writes raw Lottie JSON (layers, trim paths, bezier handles, Skottie slots) | MIT | `npx skills add diffusionstudio/lottie` |
| ☐ | Revideo / Motion Canvas — `midrender/revideo` | TS, Canvas API, generators (`yield*`) | Server-side render API, step-by-step animation, no licence fee | Imperative timeline; headless render; audio; Node API. Motion Canvas skill fixes Vite ESM/CJS via `createRequire` | MIT | `npx claude-code-templates@latest --skill video/motion-canvas` |
| ☐ | HyperFrames | HTML → MP4 | Batch processing for agents | Whisper captions, title cards, lower-thirds, crossfades over a whole `/raw` folder | ? | `npx hyperframes` |
| ☐ | manim-skill — `Yusuke710/manim-skill` | Python Manim, Kokoro TTS | 3Blue1Brown-style explainers | narration.txt → local TTS → script.py timed to audio → captions → video.mp4; stored in `~/.manim-skill/<slug>/`; browser player, press `t` to capture frame+scene for feedback | MIT | `git clone https://github.com/Yusuke710/manim-skill` |
| ☐ | claude-manim-skill — `av-simi2/claude-manim-skill` | manimgl | Grant Sanderson's engine | install.sh fixes Python 3.12+ `pkg_resources` via setuptools | ? | `install.sh` |
| ☐ | Other Manim: `AureClai/claude-code-manim-skills`, `nousresearch/hermes-agent/manim-video`, AITMPL `video/manim` | Manim | Mobjects, VGroup, MathTex | — | ? | — |
| ☐ | mcp-motion — `MotionShark123/motion-canvas-protocol` | MCP | Math animation tools | 15+ tools (draw_coordinate_system, plot_function, write_tex); SVG in terminal + live at localhost:3030 | ? | `claude mcp add mcp-motion npx @ahmeterdempmk/mcp-motion` |
| ☐ | KruseMedia — `krusemediallc/video-editor-agent` | HyperFrames, whisper.cpp+VAD, FFmpeg, ElevenLabs | Short-form editing, style cloning | "edit this like <ref>"; 3-layer QA (`tools/video-qa`, layer 3 = Gemini AV); B-roll via Puppeteer/Screen Studio/OpenArt MCP/Arcads; CapCut export (pyJianYingDraft); timeline review comments (here-now) | Open source; optional API keys | `bash scripts/setup.sh --demo` |
| ☐ | Claude-Editor — `lanayepifanova/Claude-Editor` | Node 22+, FFmpeg, whisper-cpp, ProRes | Talking-head, data-not-conversation | JSON manifest edits; ProRes alpha overlays; NEW-VIDEO.md (61 lines) + session-cost.py | Free, local | open folder with CLAUDE.md |
| ☐ | chrislema/videoeditor | FFmpeg, OpenCV, whisper | 8-stage pipeline (commands 00–07) | Silence trim, Haar face crop, Warm-Punch grade, -16 LUFS master, rhetorical pacing, Big Shoulders captions | ? | open folder, run `00-process-video.md` |
| ☐ | Melvynx/video-agent-skills, ElSalvatore-sys/video-editor-plugin | ffmpeg, yt-dlp, whisper.cpp, Remotion | 19 slash commands | Instagram audit via Treg; ElevenLabs Dubbing with cloned voice | ? | — |
| ☐ | Claude Motion (claimed Anthropic official) | Claude Artifacts | Corporate explainers | Claimed beta on Team/Enterprise; export to Adobe/Runway/HeyGen/Descript | — | **Very doubtful — verify** |

Also: `voidforall/awesome-video-as-code` — curated list of video-as-code tools.

## Already installed in this Claude Code (check first)
`ecc:remotion-video-creation`, `ecc:manim-video`, `ecc:video-editing`, `ecc:motion-foundations`,
`ecc:motion-patterns`, `ecc:motion-advanced`, `ecc:motion-ui`, `ecc:videodb`, `ecc:fal-ai-media`,
`adobe-for-creativity:adobe-edit-quick-cut`. Local: ffmpeg (2025-11 full build), Python 3.8 + Pillow.
