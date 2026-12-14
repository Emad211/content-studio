# Repo and tool verification: Claude motion-graphics stack

Verified: 2026-10-27. Stars, licence, and push dates are from the GitHub API at check time. README facts come from the default branch.

## Summary

- **Exists (all 28 GitHub repos on the list resolve):** 28 of 28, including the HyperFrames repo at `heygen-com/hyperframes`.
- **Redirect:** `redotvideo/revideo` returns HTTP 301 to `midrender/revideo`. It is the same repo under its old org name.
- **Not found as claimed:** nothing 404'd. Two URLs did not match their claims (see Discrepancies).
- **Official Anthropic feature:** none found. `anthropic.com/news` has no motion, video, or animation announcement, and no repo under the `anthropics` org matches "claude motion".

## Verification table (GitHub)

| # | Claimed repo | Real URL | Exists | Stars | Licence | Last push | Archived | Verdict |
|---|---|---|---|---|---|---|---|---|
| 1 | ItsssssJack/claude-video-2 | https://github.com/ItsssssJack/claude-video-2 | Yes | 90 | MIT | 2026-10-21 | No | Exists. "21 styles" confirmed in README. |
| 2 | remotion-dev/claude-code-plugin | https://github.com/remotion-dev/claude-code-plugin | Yes | 64 | none | 2026-10-26 | No | Exists, but the README says it is an internal package with no docs. Use `remotion-dev/skills` instead. |
| 3 | remotion-dev/skills | https://github.com/remotion-dev/skills | Yes | 5,758 | none | 2026-10-26 | No | Exists. Official Remotion Agent Skills. |
| 4 | remotion-dev/remotion | https://github.com/remotion-dev/remotion | Yes | 67,974 | NOASSERTION (custom Remotion licence) | 2026-10-26 | No | Exists. Licence needs review for commercial use. |
| 5 | Remocn/remocn | https://github.com/Remocn/remocn | Yes | 1,649 | MIT | 2026-10-23 | No | Exists. Component count is not 394 (see Discrepancies). |
| 6 | lifeprompt-team/remotion-scenes | https://github.com/lifeprompt-team/remotion-scenes | Yes | 65 | MIT | 2026-02-05 | No | Exists. "201 scenes" confirmed. Last push is Feb 2026. |
| 7 | codeverbojan/remotion-cinematic | https://github.com/codeverbojan/remotion-cinematic | Yes | 21 | MIT | 2026-04-25 | No | Exists. Remotion SaaS demo template with a `.claude/CLAUDE.md` skill. |
| 8 | itsjwill/vanta | https://github.com/itsjwill/vanta | Yes | 155 | NOASSERTION (README shows MIT badge) | 2026-07-26 | No | Exists. Large ML-heavy Remotion engine. Licence metadata conflicts with README. |
| 9 | diffusionstudio/editor | https://github.com/diffusionstudio/editor | Yes | 3,411 | MPL-2.0 | 2026-10-18 | No | Exists. Desktop app (macOS and Windows x64) with agent MCP tools. |
| 10 | diffusionstudio/lottie | https://github.com/diffusionstudio/lottie | Yes | 5,632 | MIT | 2026-07-25 | No | Exists. Generates Lottie JSON, not video. |
| 11 | diffusionstudio/core | https://github.com/diffusionstudio/core | Yes | 1,249 | MPL-2.0 | 2025-11-18 | No | Exists. Browser WebCodecs engine. Last push Nov 2025. |
| 12 | diffusionstudio/open-projects | https://github.com/diffusionstudio/open-projects | Yes | 126 | MIT | 2026-09-22 | No | Exists. Worked examples. |
| 13 | midrender/revideo | https://github.com/midrender/revideo | Yes | 4,148 | MIT | 2026-07-15 | No | Exists. The real Revideo repo. |
| 14 | redotvideo/revideo | (redirects to midrender/revideo) | Redirect | 4,148 | MIT | 2026-07-15 | No | Same repo. HTTP 301. |
| 15 | motion-canvas/motion-canvas | https://github.com/motion-canvas/motion-canvas | Yes | 19,502 | MIT | 2026-07-02 | No | Exists. No Claude-specific install in README. |
| 16 | HyperFrames | https://github.com/heygen-com/hyperframes | Yes | 73,333 | Apache-2.0 | 2026-10-27 | No | Exists. npm `hyperframes` v0.8.207, updated 2026-10-27. |
| 17 | Yusuke710/manim-skill | https://github.com/Yusuke710/manim-skill | Yes | 182 | MIT | 2026-10-07 | No | Exists. macOS-oriented install. |
| 18 | av-simi2/claude-manim-skill | https://github.com/av-simi2/claude-manim-skill | Yes | 1 | MIT | 2026-04-01 | No | Exists. Uses manimgl (3b1b), not Manim Community. |
| 19 | AureClai/claude-code-manim-skills | https://github.com/AureClai/claude-code-manim-skills | Yes | 1 | MIT | 2026-01-29 | No | Exists. French README. Has Windows install steps. |
| 20 | NousResearch/hermes-agent (manim-video) | https://github.com/NousResearch/hermes-agent | Yes | 257,500 | MIT | 2026-10-27 | No | Exists. `skills/creative/manim-video/SKILL.md` is confirmed. Stars are for the whole Hermes agent. |
| 21 | MotionShark123/motion-canvas-protocol | https://github.com/MotionShark123/motion-canvas-protocol | Yes | 3 | Apache-2.0 | 2026-06-07 | No | Exists. Its MCP server is `@ahmeterdempmk/mcp-motion` on npm (v0.2.1). |
| 22 | krusemediallc/video-editor-agent | https://github.com/krusemediallc/video-editor-agent | Yes | 49 | none | 2026-10-26 | No | Exists. No licence, so reuse is not clearly permitted. |
| 23 | lanayepifanova/Claude-Editor | https://github.com/lanayepifanova/Claude-Editor | Yes | 1 | none | 2026-10-22 | No | Exists. macOS-only per README. |
| 24 | chrislema/videoeditor | https://github.com/chrislema/videoeditor | Yes | 18 | none | 2026-10-13 | No | Exists. Talking-head pipeline, tested on macOS. Repo has no description. |
| 25 | Melvynx/video-agent-skills | https://github.com/Melvynx/video-agent-skills | Yes | 59 | MIT | 2026-10-22 | No | Exists. Markdown skills plus a render engine. Has a Windows install section. |
| 26 | ElSalvatore-sys/video-editor-plugin | https://github.com/ElSalvatore-sys/video-editor-plugin | Yes | 6 | none | 2026-02-24 | No | Exists. ffmpeg and Remotion plugin. Install is brew-based. |
| 27 | voidforall/awesome-video-as-code | https://github.com/voidforall/awesome-video-as-code | Yes | 2 | CC0-1.0 | 2026-10-03 | No | Exists. Curated link list, not a tool. |
| 28 | davila7/claude-code-templates (video/motion-canvas, video/manim) | https://github.com/davila7/claude-code-templates | Yes | 32,928 | MIT | 2026-10-27 | No | Exists. Both paths confirmed: `cli-tool/components/skills/video/motion-canvas/SKILL.md` and `.../video/manim/SKILL.md`. These are generic framework guides. |

## Non-GitHub URLs and packages

| Item | Result | Notes |
|---|---|---|
| https://remocn.dev/llms-components.txt | Exists (200) | Component index with 180 table rows. Tiers: 174 `remocn`, 5 `remocn-template`. |
| https://studio.remocn.dev | 404 | Not reachable. The README points to Remocn Studio at remocn.studio (a free, open-source macOS app). |
| https://remocn.dev (home) | 200 | Titled "Remocn - Make a product demo video with your AI agent". |
| https://awesomeclaude.ai/claude-motion-graphics | 200 | Titled "Claude Motion Graphics: 17 Styles, Prompts + Free Skill". This is a listing page. Its "17 styles" is a claim on the page, not a verified repo count. |
| https://www.revid.ai/claude-motion-graphics | 200 | Marketing page for Revid ("64 most-liked videos made with Claude Opus 5.5"). Not a Claude Code skill. |
| npm `hyperframes` | Exists | v0.8.207, Apache-2.0, description "Make videos with code and AI agents: write HTML, render MP4". Repo: `heygen-com/hyperframes`. |
| npm `@ahmeterdempmk/mcp-motion` | Exists | v0.2.1, Apache-2.0. MCP server with `write_tex` and `plot_function` tools for math animations. Repo field points to `MotionShark123/motion-canvas-protocol`. |

## Official Anthropic "Claude Motion" check

- `anthropic.com/news` (fetched via r.jina.ai, 2026-10-27): the page shows the Claude Opus 5.5 headline and no motion, video, or animation feature.
- `gh search repos "claude motion"` returns many community repos, none under `anthropics`.
- Conclusion: no official Anthropic feature found. All "Claude motion" tools are third-party.

## Community "claude motion" repos found in search (not on the original list)

| Repo | Stars | Last push | Note |
|---|---|---|---|
| howseen-ai/claude-motion-design | 697 | 2026-10-27 | Claude Code skill: HTML + Playwright + ffmpeg |
| whaleyxbt/claude-motion | 683 | 2026-10-27 | "A motion design toolkit for coding agents" |
| Hype-yolo/claude-motion-skill | 80 | 2026-10-26 | Public beta, 47 open-source cases |
| lemomo-ai/lemo-opuscar | 8,278 | 2026-10-24 | 59 styles (relevant to the style-count claims) |
| Vincentwei1021/mg-styles-15 | 2,317 | 2026-10-05 | 15 styles (linked from awesomeclaude) |

## Per-repo notes

### 1. ItsssssJack/claude-video-2 (90 stars, MIT, pushed 2026-10-21)
- Install: copy the folder to `~/.claude/skills/claude-video-studio/`, then say "make me a motion graphic" in Claude Code.
- Requirements: Node 22 or newer, and ffmpeg (`brew install ffmpeg` in the README). Claude checks for them and tells you the fix.
- Confirmed "21 styles" in README. Styles are in `styles/`, each with a `STYLE.md`.
- Optional AI clips via Higgsfield, which needs `HIGGSFIELD_API_KEY` in a project `.env`.
- Gallery runs with `python3 ~/.claude/skills/claude-video-studio/scripts/gallery.py`. The README does not mention Windows. Expect to adjust the `python3` call on Windows.

### 2. remotion-dev/claude-code-plugin (64 stars, no licence, pushed 2026-10-26)
- README is "This is an internal package and has no documentation." Not a usable install guide.
- Use `remotion-dev/skills` for the actual Claude Code integration.

### 3. remotion-dev/skills (5,758 stars, no licence, pushed 2026-10-26)
- Install: `npx skills add remotion-dev/skills`, or `gh skill install remotion-dev/skills`.
- `bun create video` also offers to add the skills when you start a new Remotion project.
- Upgrade path covers Remotion, Mediabunny, and installed skills.
- Works with Claude Code, Codex, Kimi Code, and Cursor per README.

### 4. remotion-dev/remotion (67,974 stars, custom licence, pushed 2026-10-26)
- Start a project with `npx create-video@latest`. Requires Node.js.
- Licence: README says Remotion has a special licence and a company licence is needed in some cases. Check it before commercial use.
- The Remotion Agent Skills link in the README points to remotion.dev/docs/ai/skills.
- Runs on Windows through Node (no Windows-specific section in the README).

### 5. Remocn/remocn (1,649 stars, MIT, pushed 2026-10-23)
- Copy-paste component library for Remotion, built on shadcn. Install one component with `npx shadcn@latest add @remocn/blur-reveal`.
- Plugin: `/plugin install remocn --marketplace Remocn/remocn`. Skill: `npx skills add Remocn/remocn --yes`.
- Remotion is a prerequisite. Components are copied into your project, not installed as a dependency.
- Index has 180 components (not 394). Each component lists Length, Vibe, Tier, and Deps.

### 6. lifeprompt-team/remotion-scenes (65 stars, MIT, pushed 2026-02-05)
- Confirmed 201 scenes (README "Total: 201 scenes").
- Install: `npx degit lifeprompt-team/remotion-scenes my-video`, then `npm install` and `npm run dev`. Requires Node.js 18+.
- Single scene: `npx degit lifeprompt-team/remotion-scenes/src/scenes/TextAnimations my-text-animations`.
- Last push Feb 2026, so it may be stale.

### 7. codeverbojan/remotion-cinematic (21 stars, MIT, pushed 2026-04-25)
- Install: `npx degit codeverbojan/remotion-cinematic my-video`, then `npm install` and `npm run studio`.
- Ships `.claude/CLAUDE.md` so Claude Code knows the template API.
- Figma import needs `FIGMA_TOKEN`. Screenshot import needs `ANTHROPIC_API_KEY`.
- Test suite claims 509 tests (`npm test`).

### 8. itsjwill/vanta (155 stars, licence NOASSERTION, pushed 2026-07-26)
- Install: `git clone https://github.com/itsjwill/vanta.git`, `npm install`, `npm start` (Remotion Studio), `npm run render`.
- README says "No API keys" and "combines 40+ open source repositories".
- Licence: README shows an MIT badge, but GitHub reports no detected licence. The README also notes past licence problems with some models (Wav2Lip is non-commercial, V-Express is research-only).
- Some models need about 12GB VRAM. This is a heavy stack, not a lightweight Claude Code skill.

### 9. diffusionstudio/editor (3,411 stars, MPL-2.0, pushed 2026-10-18)
- Desktop app for macOS (Apple Silicon) and Windows (x64). Built for agents.
- The app registers its MCP server with Claude Code, so you ask in plain language.
- Also `npx skills add diffusionstudio/skills` (that repo was not on the list).
- Exposes `diffusion` CLI commands for media inspection: probe, grab, filmstrip, waveform, transcribe, listen, capture. There are 7 inspection commands, not 9 (see Discrepancies).

### 10. diffusionstudio/lottie (5,632 stars, MIT, pushed 2026-07-25)
- Install: `npx skills add diffusionstudio/lottie`.
- Generates Lottie JSON animations, not MP4 video. Put FPS and frame count in the prompt.

### 11. diffusionstudio/core (1,249 stars, MPL-2.0, pushed 2025-11-18)
- Install: `npm install @diffusionstudio/core`.
- Needs special HTTP headers for SharedArrayBuffer (see README).
- Renders carry a "Made with Diffusion Studio" watermark unless you buy a licence key. The key is verified offline.
- Last push Nov 2025, which is the oldest activity in this group.

### 12. diffusionstudio/open-projects (126 stars, MIT, pushed 2026-09-22)
- Worked examples for Diffusion Studio. Includes a `take-on-me` Claude skill that makes a pencil-animation style film.

### 13. midrender/revideo (4,148 stars, MIT, pushed 2026-07-15)
- Install: `npm init @revideo@latest`.
- Scenes are plain TypeScript, so Claude or Codex can write them from a prompt.
- Renders locally or via the Midrender cloud render endpoint.

### 14. redotvideo/revideo
- HTTP 301 to `midrender/revideo`. Same repo, same stars. Use `midrender/revideo` in the research doc.

### 15. motion-canvas/motion-canvas (19,502 stars, MIT, pushed 2026-07-02)
- TypeScript generator-based animation library plus a real-time editor.
- Built for explanatory vector animation with voice-over sync.
- Install is `npm install` and `npx lerna run build`. No Claude-specific setup in the README.
- Claude integration exists only through `claude-code-templates` (see #28).

### 16. HyperFrames, real repo `heygen-com/hyperframes` (73,333 stars, Apache-2.0, pushed 2026-10-27)
- Install for Claude Code: `claude plugin marketplace add heygen-com/hyperframes`, then `claude plugin install hyperframes@hyperframes`. Auto-update can be enabled under `/plugin`.
- Or `npx skills add heygen-com/hyperframes`. Update with `npx hyperframes skills update`.
- Requirements: Node.js 22+ and FFmpeg. Renders frame by frame in headless Chrome. Docker is supported.
- Has a Windows section in the README (`# Windows` heading present), plus macOS and Linux sections.
- npm package `hyperframes` v0.8.207 matches the repo.

### 17. Yusuke710/manim-skill (182 stars, MIT, pushed 2026-10-07)
- Install: `git clone`, then `brew install cairo pkg-config ffmpeg`, `brew install --cask mactex-no-gui`, then `uv sync`.
- LaTeX (MacTeX) is required for `Tex` and `MathTex`.
- Includes local Kokoro TTS for voice-over, no API key.
- Install commands are macOS-only as written.

### 18. av-simi2/claude-manim-skill (1 star, MIT, pushed 2026-04-01)
- Uses manimgl (3b1b), not Manim Community. Install `pip install manimgl setuptools`.
- Requires Python 3.10 or newer. System libraries via `apt` (Linux).
- Windows is not documented.

### 19. AureClai/claude-code-manim-skills (1 star, MIT, pushed 2026-01-29)
- Install: `pip install manim`, then FFmpeg via `winget install ffmpeg` (Windows), `brew`, or `apt`.
- Windows copy step: `copy /Y manim %USERPROFILE%\.claude\skills\manim`.
- Commands: `/manim` for generating animations, plus a long-video assembly workflow.
- README is in French.

### 20. NousResearch/hermes-agent, manim-video skill (257,500 stars for the agent, MIT, pushed 2026-10-27)
- Skill path confirmed: `skills/creative/manim-video/SKILL.md`, with `references/` and `scripts/setup.sh`.
- Frontmatter lists platforms `linux, macos, windows`.
- Hermes itself has a native Windows PowerShell installer (no WSL required). Its README says the installer handles Python 3.14, Node, FFmpeg, and ripgrep.
- Hermes is a separate agent product. The skill is plain markdown and may be copied into Claude Code, but I did not test that.

### 21. MotionShark123/motion-canvas-protocol (3 stars, Apache-2.0, pushed 2026-06-07)
- Install: `claude mcp add mcp-motion npx @ahmeterdempmk/mcp-motion`.
- The MCP server exposes `write_tex` and `plot_function` for math animations (npm v0.2.1, Apache-2.0).
- Very new and low adoption. Treat as experimental.

### 22. krusemediallc/video-editor-agent (49 stars, no licence, pushed 2026-10-26)
- Claude Code skill pack for short-form video editing. Needs Python 3.10+, Node.js 20+, ffmpeg/ffprobe.
- Runs `python3 tools/editor/editor.py` for project init, status, and resume.
- No licence file. Do not reuse without asking the author.

### 23. lanayepifanova/Claude-Editor (1 star, no licence, pushed 2026-10-22)
- Requirements: macOS, Node 22+, ffmpeg, whisper-cpp. No Windows support stated.
- Start with `NEW-VIDEO.md`.

### 24. chrislema/videoeditor (18 stars, no licence, pushed 2026-10-13)
- Eight-step talking-head pipeline: `/process-video <filename> [-HD|-4K|-portrait] [-nocaptions]`.
- Uses ffmpeg `silencedetect` and `drawtext`, plus whisper-cli for captions.
- Built and tested on macOS with Homebrew. The README says Linux works, Windows is not mentioned.

### 25. Melvynx/video-agent-skills (59 stars, MIT, pushed 2026-10-22)
- Install: `npx skills add Melvynx/video-agent-skills -a claude-code` (add `-g` for global).
- Markdown-only skills. `short-editing` ships its own render engine (Node, Chrome, ffmpeg, whisper.cpp).
- Has a Windows (PowerShell) install section and says it runs on macOS, Windows, and Linux.

### 26. ElSalvatore-sys/video-editor-plugin (6 stars, no licence, pushed 2026-02-24)
- Requires ffmpeg (`brew install ffmpeg`). Whisper is optional.
- Includes a Remotion template workspace with four compositions.
- Install commands are brew-based. Windows is not covered.

### 27. voidforall/awesome-video-as-code (2 stars, CC0-1.0, pushed 2026-10-03)
- Curated list of code-driven video tools (HyperFrames, Motion Canvas, Manim, MoviePy). A reading list, not a tool.

### 28. davila7/claude-code-templates (32,928 stars, MIT, pushed 2026-10-27)
- Install via `npx claude-code-templates@latest --command <path>` or `--agent <path>`.
- Both claimed components exist:
  - `cli-tool/components/skills/video/motion-canvas/SKILL.md` (v2.0.0, MIT, references motion-canvas/motion-canvas)
  - `cli-tool/components/skills/video/manim/SKILL.md` (v1.0.0, MIT, references ManimCommunity/manim)
- These are reference guides for the frameworks. They do not add a motion-graphics pipeline.

## Discrepancies with the research document claims

| Claim | Finding |
|---|---|
| "394 components" (Remocn) | Not supported. The index at `remocn.dev/llms-components.txt` has 180 component rows (174 `remocn`, 5 `remocn-template`). No "394" appears in the index or home page. |
| "201 scenes" (remotion-scenes) | Confirmed. README says "Total: 201 scenes". |
| "21 styles" (claude-video-2) | Confirmed. README says "gallery of 21 styles". |
| "17 styles" | Found only on awesomeclaude.ai's page title. Linked repos show 15 styles (mg-styles-15) and 59 styles (lemo-opuscar). Not verified against a repo that ships exactly 17. |
| "9 perception tools" | Not confirmed. The closest match is diffusionstudio/editor, which lists 7 media-inspection commands (probe, grab, filmstrip, waveform, transcribe, listen, capture). The README has no "9". |
| HyperFrames repo | Real repo is `heygen-com/hyperframes`, not a separate project. npm `hyperframes` matches it. |
| `redotvideo/revideo` | Redirects to `midrender/revideo`. Use the midrender URL. |
| `remotion-dev/claude-code-plugin` | Exists, but the README says it is internal with no docs. `remotion-dev/skills` is the usable install. |
| `itsjwill/vanta` licence | README shows MIT. GitHub reports no detected licence. Check the LICENSE file before reuse. |
| `studio.remocn.dev` | 404. Use `remocn.studio` (per README) or `remocn.dev`. |
| Official Anthropic "Claude Motion" | Not found. All Claude motion tools are third-party. |

## Top 5 most useful for Claude Code on Windows

| Rank | Repo | Stars | Why |
|---|---|---|---|
| 1 | heygen-com/hyperframes | 73,333 | Native Claude Code plugin install. Windows section in README. Apache-2.0. Node 22+ and FFmpeg. |
| 2 | remotion-dev/remotion + remotion-dev/skills | 67,974 + 5,758 | Official Remotion skills (`npx skills add remotion-dev/skills`). Check the custom licence for commercial use. |
| 3 | ItsssssJack/claude-video-2 | 90 | Free MIT skill built for Claude Code with a 21-style gallery. Windows path needs manual adjustment. |
| 4 | Remocn/remocn | 1,649 | MIT copy-paste Remotion components with a Claude Code plugin and a 180-component index. |
| 5 | diffusionstudio/editor | 3,411 | Desktop app with a Windows x64 build and MCP tools that Claude Code uses directly. MPL-2.0. |

For Manim specifically, `NousResearch/hermes-agent` (`skills/creative/manim-video`) lists Windows as a platform. `Yusuke710/manim-skill` and `av-simi2/claude-manim-skill` are macOS- or Linux-oriented.
