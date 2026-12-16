# Third-party notices

Content Studio bundles open-source skills, styles and fonts from these projects.
Each keeps its own license. The full text of each license is in `licenses/`.

| Source | License | What is bundled here | License text |
|---|---|---|---|
| [heygen-com/hyperframes](https://github.com/heygen-com/hyperframes) | Apache-2.0 | skills `captions-overlay`, `cut-the-curve`, `motion-doctrine`, `oversized-cursor`, `remotion-to-hyperframes`, `seam-craft` | `licenses/heygen-com_hyperframes.txt` |
| [nateherkai/herk-edit-kit](https://github.com/nateherkai/herk-edit-kit) | MIT | skills `cut-mistakes`, `cut-silences`, `edit-video`, `hyperframes`, `hyperframes-cli`, `hyperframes-registry`, `hyperframes-video-beats`, `short-form-edit`, `video-storytelling` | `licenses/herk.txt` |
| [Melvynx/video-agent-skills](https://github.com/Melvynx/video-agent-skills) | MIT | skills `broll`, `clips`, `short-editing`, `steal`, `studio-script` | `licenses/Melvynx_video-agent-skills.txt` |
| [PHANTOMTONYT/motion-design-skills](https://github.com/PHANTOMTONYT/motion-design-skills) | MIT | skills `3d-toy-character`, `data-story-charts`, `hand-drawn-cartoon`, `kinetic-typography`, `system-diagram-animation` | `licenses/PHANTOMTONYT_motion-design-skills.txt` |
| [Jakeschincariol/instagram-agent-skill](https://github.com/Jakeschincariol/instagram-agent-skill) | MIT | skills `ig-audit`, `ig-caption`, `ig-carousel`, `ig-human`, `ig-plan`, `ig-profile`, `ig-reel`, `ig-repurpose`, `ig-viral` | `licenses/ig.txt` |
| [elevenlabs/skills](https://github.com/elevenlabs/skills) | MIT | skills `elevenlabs-*` (8) | `licenses/elevenlabs_skills.txt` |
| [diffusionstudio/lottie](https://github.com/diffusionstudio/lottie) | MIT | skill `text-to-lottie` | `licenses/diffusionstudio_lottie.txt` |
| [ItsssssJack/claude-video-2](https://github.com/ItsssssJack/claude-video-2) | MIT | 21 styles in `styles/_imported-claude-video-2/` | `licenses/ItsssssJack_claude-video-2.txt` |
| Vazirmatn, Markazi Text, Lalezar, Aref Ruqaa, Noto Nastaliq Urdu, Instrument Serif | SIL OFL 1.1 | fonts in `brand/fonts/` | `licenses/fonts-OFL.txt` |

Downloaded at first use, not bundled: [givia/whisper-large-v3-turbo-persian](https://huggingface.co/givia/whisper-large-v3-turbo-persian) (v6, by givia, fine-tuned from openai/whisper-large-v3-turbo), [CC-BY-4.0](https://creativecommons.org/licenses/by/4.0/). `tools/transcribe_local.py` fetches it from Hugging Face and converts it to CTranslate2 fp16 for faster-whisper; the weights are otherwise unchanged.

Several bundled skills were edited here: their Windows paths were removed and they were adapted to this studio's rules.

Not bundled: the Remotion skills (`remotion-dev/skills` ships without a license, and Remotion itself needs a paid company licence above its small-team threshold). The studio renders with HyperFrames instead.

Everything else is © 2026 Emad211 under the MIT license in `LICENSE`. That covers `CLAUDE.md`, 7 skills (`blender-motion`, `creator-edit`, `motion-graphics`, `self-improve`, `social-hooks`, `video-editing`, `visual-research`), 22 styles, `rules/`, `tools/`, `samples/` and the templates in `brand/`.
