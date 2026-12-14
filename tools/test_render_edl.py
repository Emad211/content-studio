import json
import os
import shutil
import subprocess
import sys
import unittest

TOOLS_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.dirname(TOOLS_DIR)
TMP_BASE = os.path.join(ROOT_DIR, ".tmp", "test_render_edl")

if TOOLS_DIR not in sys.path:
    sys.path.insert(0, TOOLS_DIR)

import render_edl  # noqa: E402


def _run_py(args):
    return subprocess.run(
        [sys.executable, os.path.join(TOOLS_DIR, "render_edl.py"), *args],
        capture_output=True, text=True,
    )


class TestRenderEdl(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        os.makedirs(TMP_BASE, exist_ok=True)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(TMP_BASE, ignore_errors=True)

    def test_36_clip_cfr_sync_and_loudnorm(self):
        work = os.path.join(TMP_BASE, "cfr36")
        os.makedirs(work, exist_ok=True)
        src = os.path.join(work, "src.mp4")
        subprocess.run(
            ["ffmpeg", "-v", "error", "-y",
             "-f", "lavfi", "-i", "testsrc2=size=640x360:rate=30:duration=20",
             "-f", "lavfi", "-i", "sine=frequency=440:sample_rate=48000:duration=20",
             "-ac", "2", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", src],
            check=True,
        )

        fps = 30
        segments = []
        planned_frames = 0
        for i in range(36):
            t0 = round(0.17 + i * 0.50, 3)
            t1 = round(t0 + 0.36, 3)
            segments.append({"in": t0, "out": t1, "zoom": 1.0, "focus": [0.5, 0.5]})
            planned_frames += round(t1 * fps) - round(t0 * fps)

        edl_path = os.path.join(work, "edl.json")
        out_path = os.path.join(work, "out.mp4")
        with open(edl_path, "w", encoding="utf-8") as f:
            json.dump({
                "source": "src.mp4",
                "out": "out.mp4",
                "size": [360, 640],
                "fps": fps,
                "segments": segments,
                "audio": {"lufs": -14, "tp": -1, "fade": 0.02},
            }, f)

        res = _run_py([edl_path])
        self.assertEqual(res.returncode, 0, msg=res.stdout + "\n" + res.stderr)
        self.assertTrue(os.path.isfile(out_path))

        actual_frames, v_dur, a_dur = render_edl.probe_output_counts(out_path)
        self.assertEqual(actual_frames, planned_frames)
        self.assertIsNotNone(v_dur)
        self.assertIsNotNone(a_dur)
        av_delta = abs(v_dur - a_dur)
        self.assertLess(av_delta, 1.0 / fps, msg=f"A/V delta {av_delta:.4f}s >= 1 frame")

        _, meas_tp, ch_peaks = render_edl.check_audio_peaks(out_path, -1.0)
        self.assertIsNotNone(meas_tp)
        self.assertLessEqual(meas_tp, -0.5)
        for pk in ch_peaks.values():
            self.assertLess(pk, -0.05)

    def test_hdr_bt2020_pq_triggers_hdr_path(self):
        work = os.path.join(TMP_BASE, "hdr")
        os.makedirs(work, exist_ok=True)
        src = os.path.join(work, "hdr_pq.mp4")
        subprocess.run(
            ["ffmpeg", "-v", "error", "-y",
             "-f", "lavfi", "-i", "testsrc2=size=640x360:rate=30:duration=2",
             "-f", "lavfi", "-i", "sine=frequency=440:sample_rate=48000:duration=2",
             "-ac", "2", "-c:v", "libx264", "-pix_fmt", "yuv420p10le",
             "-x264-params", "colorprim=bt2020:transfer=smpte2084:colormatrix=bt2020nc",
             "-colorspace", "bt2020nc", "-color_primaries", "bt2020", "-color_trc", "smpte2084",
             "-c:a", "aac", "-b:a", "192k", src],
            check=True,
        )

        edl_path = os.path.join(work, "edl.json")
        out_path = os.path.join(work, "out.mp4")
        with open(edl_path, "w", encoding="utf-8") as f:
            json.dump({
                "source": "hdr_pq.mp4",
                "out": "out.mp4",
                "size": [360, 640],
                "fps": 30,
                "segments": [{"in": 0.1, "out": 1.1}],
                "audio": {"lufs": -14, "tp": -1, "fade": 0.02},
            }, f)

        stop_res = _run_py([edl_path, "--hdr", "stop"])
        self.assertNotEqual(stop_res.returncode, 0)
        self.assertIn("HDR source detected", stop_res.stderr)

        tm_res = _run_py([edl_path])
        self.assertEqual(tm_res.returncode, 0, msg=tm_res.stdout + "\n" + tm_res.stderr)
        self.assertIn("HDR detected (pq:", tm_res.stdout)
        self.assertIn("tonemapping to BT.709", tm_res.stdout)

        out_meta = render_edl.probe_video(out_path)
        self.assertEqual(out_meta["pix_fmt"], "yuv420p")
        self.assertEqual(out_meta["color_primaries"], "bt709")
        self.assertEqual(out_meta["color_transfer"], "bt709")
        self.assertEqual(out_meta["color_space"], "bt709")
        actual_frames, _, _ = render_edl.probe_output_counts(out_path)
        self.assertEqual(actual_frames, 30)

    def test_assert_frame_count_fails_loudly(self):
        with self.assertRaises(RuntimeError):
            render_edl.assert_frame_count(100, 99, "dummy.mp4")


if __name__ == "__main__":
    unittest.main()
