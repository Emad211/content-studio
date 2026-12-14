# Edit tech research: matting, transcript cuts, reframing (tested 2026-10-27)

Hardware: RTX 4060 Laptop, 8 GB VRAM, driver 581.29. venv-gpu torch 2.8.0+cu128 (CUDA available). venv-light Python 3.12, elevenlabs 2.74.1, opencv 5.0.
Nothing was installed on C:. No new venv was needed: RVM TorchScript runs on venv-gpu's torch alone. Weights live in `$STUDIO_TOOLBOX\models\`.

## 1. Tool comparison (licence and platform checked from READMEs where noted)

| Tool | Task | Licence | Windows/CUDA | Tested here | Verdict |
|---|---|---|---|---|---|
| **Robust Video Matting (RVM)** | Human video alpha matte, recurrent (temporal) | GPL-3.0 (code and weights, per README) | Pure torch; TorchScript/ONNX weights | **Yes** | **Default.** Good hair, temporally stable, fast. GPL means derivative works must be GPL. |
| MatAnyone / MatAnyone2 (CVPR 2025) | Memory-based video matting, needs first-frame mask | Check repo (S-Lab style licence) | Conda py3.10 + `pip install -e .`, CUDA | No (not installed) | Best candidate for hero shots if licence allows. Heavier; measure before adopting. |
| BackgroundMattingV2 / MODNet | Per-frame matting (MODNet also real-time) | Check repo | torch | No | Per-frame, flicker risk. Use only if RVM fails. |
| rembg (U2Net/BiRefNet) | Per-frame mask via frames | MIT | onnxruntime | No | Flickers on video; hair weaker than RVM. Fallback for stills. |
| SAM 2 / SAM 3 | Segmentation (masks, not alpha) | Apache-2.0 (SAM 2) | torch | No | Use to seed a mask for MatAnyone; hard hair edges are poor. |
| MediaPipe selfie seg | Mask, real-time on CPU | Apache-2.0 | Works | No | Coarse edges. Good for preview only. |
| ffmpeg chromakey | Green-screen only | LGPL | Yes | No | Needs a green screen; not applicable to existing footage. |

## 2. Recommended pipeline per task

### A. Background replacement (tested: RVM)
```
$STUDIO_TOOLBOX\venv-gpu\Scripts\python.exe -I tools\bg_replace_rvm.py IN.mp4 OUT.mp4 ^
  --model $STUDIO_TOOLBOX\models\rvm_mobilenetv3_fp32.torchscript --choke 1 --feather 1 [--bg plate.png]
```
- Measured on the test clip (640x360, 240 frames, GPU): 6.75 s wall including libx264 encode, i.e. ~35 fps, **1.48x realtime**, peak VRAM 0.14 GB.
- Same clip upscaled to 1280x720 (72 frames): 5.33 s, **0.56x realtime**, peak VRAM 0.49 GB. So **720p is not realtime with this script**. The encoder and frame copies run serially in one process. Next steps if speed matters: fp16 model, NVENC (`h264_nvenc`), and a thread for decode/encode.
- CPU, 360p: 0.30 s/frame, 0.14x realtime. Use GPU.
- Quality at 4x zoom on hair: soft, no visible halo, no solid cut-out edge. Judged on one 10 s clip only.

### B. Transcript and cut plan (tested with synthetic speech)
```
$STUDIO_TOOLBOX\venv-light\Scripts\python.exe -I tools\transcribe.py IN.mp4   (then cut_plan.py IN.edit/transcript.json)
... plan IN.scribe.json --edl IN.edl.json --max-gap 0.6 --gap-pad 0.15
... render IN.mp4 IN.edl.json OUT.mp4
```
- Scribe v2 call: `model_id="scribe_v2"`, `timestamps_granularity="word"`, `tag_audio_events=True`. Key read from env, never printed.
- Test: a 14 s SAPI speech WAV with "um/uh" and one repeated sentence. Scribe returned 69 items. The plan removed the first take (0.2-3.88 s), 3 fillers and 2 silences (>0.6 s). Output 8.08 s. Render worked.
- Caveat: this used synthetic TTS, not a real speaker. Real word accuracy and filler recall are **not measured**. Review the EDL before render.
- Repeated-take rule drops the EARLIER copy when a later sentence matches at >= 0.9 similarity (normalised, fillers removed). Deliberate repeats for emphasis will also be cut. Check the drops list.
- Speaker diarization (`diarize=True`) and audio-event tags are available per Scribe docs but **not tested**.

### C. Silence and filler cutting, alternative (not tested here)
`auto-editor` (github.com/WyattBlue/auto-editor). Its README says the repo is public domain (Unlicense), but check the release binaries. It does audio/motion silence cuts well. Filler words need the transcript, so keep the Scribe planner for those.

### D. Face-aware 9:16 reframing (tested: YuNet)
```
$STUDIO_TOOLBOX\venv-light\Scripts\python.exe -I tools\face_reframe_yunet.py IN.mp4 OUT.mp4 ^
  --model $STUDIO_TOOLBOX\models\face_detection_yunet_2023mar.onnx --smooth 0.85 --out-width 1080
```
- Test (640x360 -> 540x960): 242 frames, face found in 100%, 2.05 s total (~118 fps, CPU). Visual check: face centred in the vertical crop.
- The crop is H*9/16 wide. With a 1080p source the crop is 608 px, so output is upscaled to 1080x1920. Consider a 1440p source.
- Multi-face and speaker switching are not handled (largest face only).

### E. Screen recording + facecam compositing (not built)
Plan: ffmpeg `overlay` of the RVM-matted facecam (alpha as `format=rgba` + `alphamerge`) over the screen track, scaled to a corner. Not tested in this session.

## 3. Gotchas
- RVM TorchScript: a single frame must be 4D `[1,3,H,W]`. A 5D `[1,1,3,H,W]` input fails with "Tensors must have same number of dimensions".
- RVM is recurrent. Each cut or seek resets the state. Process each continuous take separately, then concatenate.
- Shot-level: edges are only as good as the source. Motion blur and compression at 360p hide errors. Re-test at 1080p with the real footage before trusting it.
- No despill, light wrap or colour match is implemented yet. Add these as a second step on the composite.
- Tiny clips show the best case. Measure on a 60 s real clip before committing to a speed target.
- Scribe timings are for the audio. For video with a cut, render uses the same timeline, so sync holds if the audio is untouched.

## 4. Test artefacts
- Test clip: Mixkit 10457 (360p, 10 s, no audio track). Downloaded, used, then deleted per request.
- Test speech: SAPI WAV, deleted after test.
- Weights kept at `$STUDIO_TOOLBOX\models\`: `rvm_mobilenetv3_fp32.torchscript` (15.5 MB), `face_detection_yunet_2023mar.onnx` (233 KB).
- Scripts: `tools\bg_replace_rvm.py`, `transcript_cuts.py`, `face_reframe_yunet.py`.
