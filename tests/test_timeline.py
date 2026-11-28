"""Regression tests for confirmed VFR cuts and straight-cut recovery."""
import argparse
import array
from fractions import Fraction
import json
import math
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from test_mo_rong import ff, kvt
import timeline


class TestTimeline(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.temp.cleanup)
        cls.folder = Path(cls.temp.name)
        cls.video = cls.folder / "source.mp4"
        # The third kept segment changes both image brightness and tone at 4.4 s.
        ff("-f", "lavfi", "-i", "color=black:s=96x96:r=30:d=6",
           "-f", "lavfi", "-i",
           "aevalsrc='0.2*sin(2*PI*440*t)*(lt(t,4.4)+2*gte(t,4.4))':s=48000:d=6",
           "-vf", "drawbox=c=white:t=fill:enable='gte(t,4.4)',select='if(lt(t,3),1,not(mod(n,2)))'",
           "-fps_mode", "vfr", "-c:v", "libx264", "-c:a", "aac", str(cls.video))
        cls.transcript = cls.folder / "words.json"
        cls.transcript.write_text(json.dumps([{"words": [{"w": "cuối", "s": 4.5, "e": 4.7, "p": 1}]}]),
                                  encoding="utf-8")

    def cut(self, name):
        output = self.folder / (name + ".mp4")
        with patch.object(kvt, "detect_silence_auto",
                          return_value=([kvt.Seg(1.3, 2.5), kvt.Seg(2.85, 4.0)], -40)):
            report = kvt.cmd_cat_lang(argparse.Namespace(
                input=str(self.video), output=str(output), che_do="am-luong", nguong=-40,
                lang_toi_thieu=0.5, dem=0, giu_toi_thieu=0.1, chuyen_mo=0.2,
                khong_giu_dong_tac=True, chi_xem=False, timeline=True, transcript=str(self.transcript)))
        return output, report, json.loads(Path(report["timeline_json"]).read_text())

    def test_vfr_last_join_in_sync(self):
        self.assert_last_join_in_sync(*self.cut("fade"))

    def test_fractional_rate_last_join_in_sync(self):
        rate = Fraction(30000, 1001)
        with patch.object(kvt, "fps_of", return_value=float(rate)):
            output, report, result = self.cut("fractional")
        self.assertEqual(result["fps"], [30000, 1001])
        self.assert_last_join_in_sync(output, report, result)

    def assert_last_join_in_sync(self, output, report, result):
        import subprocess
        self.assertEqual(result["trang_thai"], "da_xac_nhan")
        self.assertEqual(len(result["doan"]), 3)
        self.assertTrue(all(join["chong_khung"] > 0 for join in result["diem_noi"]))
        self.assertEqual(result["so_khung_da_doc"], result["tong_khung"])
        fps = result["fps"][0] / result["fps"][1]

        def decode(*args):
            return subprocess.check_output(kvt.ffmpeg_base() + ["-i", str(output), *args, "-"])

        pixels = decode("-an", "-vf", "scale=1:1,format=gray", "-f", "rawvideo")
        picture_marker = next(i / fps for i, value in enumerate(pixels) if value > 128)
        samples = array.array("h")
        samples.frombytes(decode("-vn", "-ac", "1", "-ar", "48000", "-f", "s16le"))
        last_join = result["diem_noi"][-1]["bat_dau_khung"] / fps
        self.assertGreater(picture_marker, last_join)
        for start in range(round(last_join * 48000), len(samples) - 480, 480):
            rms = math.sqrt(sum(v * v for v in samples[start:start + 480]) / 480)
            if rms > 6500:
                sound_marker = start / 48000
                break
        else:
            self.fail("Không tìm thấy dấu âm thanh sau điểm nối cuối.")
        self.assertLessEqual(abs(picture_marker - sound_marker), 1 / fps + 0.01)

    def test_fallback_remaps_subtitles(self):
        _, fade_report, before = self.cut("reference")
        original_run = kvt.run

        def fail_xfade(cmd, **kwargs):
            if "-filter_complex_script" in cmd:
                graph = Path(cmd[cmd.index("-filter_complex_script") + 1]).read_text()
                if "xfade=" in graph:
                    raise kvt.KvtError("[Parsed_xfade] current rate of 1/0 is invalid")
            return original_run(cmd, **kwargs)

        with patch.object(kvt, "run", side_effect=fail_xfade):
            _, report, after = self.cut("fallback")
        self.assertTrue(report["canh_bao"])
        self.assertIn("1/0", after["ly_do_fallback"])
        self.assertTrue(all(join["actual_overlap_sec"] == 0 for join in after["diem_noi"]))
        overlap = sum(join["chong_khung"] for join in before["diem_noi"])
        self.assertEqual(after["tong_khung"] - before["tong_khung"], overlap)

        def subtitle_start(cut_report):
            return json.loads(Path(cut_report["tu_json"]).read_text())[0]["s"]

        fps = before["fps"][0] / before["fps"][1]
        self.assertAlmostEqual(subtitle_start(report) - subtitle_start(fade_report), overlap / fps, delta=0.002)

    def test_dung_with_script_and_source_words(self):
        script = self.folder / "script.txt"
        script.write_text("cuối", encoding="utf-8")
        config = self.folder / "project.json"
        config.write_text(json.dumps({
            "video": self.video.name,
            "kich_ban": {"che_do": "co_san", "tep": script.name,
                         "transcript_json": self.transcript.name},
            "loi_doc": {"che_do": "giu_tieng_goc"},
            "cat_lang_tham_so": {"che_do": "am-luong", "giu_dong_tac": False},
            "xuat": {"khung": "vua", "preset": "ultrafast", "khu_nhieu": False},
            "ket_qua": "finished.mp4",
        }), encoding="utf-8")
        with patch.object(kvt, "detect_silence_auto", return_value=([], -40)):
            self.assertEqual(kvt.main(["dung", str(config)]), 0)
        output = self.folder / "finished.mp4"
        report = json.loads(output.with_suffix(".kiem-tra.json").read_text())
        self.assertTrue(report["dat"])
        self.assertTrue(report["phu_de_ghep"])
        self.assertTrue(Path(report["timeline_json"]).is_file())
        timestamp = output.stat().st_mtime_ns
        with patch.object(kvt, "cmd_xuat", side_effect=AssertionError("Xuất lại khi cache vẫn hợp lệ")):
            self.assertEqual(kvt.main(["dung", str(config)]), 0)
        self.assertEqual(output.stat().st_mtime_ns, timestamp)
        with (patch.object(timeline, "ALGORITHM_VERSION", -1),
              patch.object(kvt, "detect_silence_auto", return_value=([], -40)),
              patch.object(kvt, "cmd_cat_lang", wraps=kvt.cmd_cat_lang) as cut,
              patch.object(kvt, "cmd_phu_de", wraps=kvt.cmd_phu_de) as subtitles):
            self.assertEqual(kvt.main(["dung", str(config)]), 0)
        cut.assert_called_once()
        subtitles.assert_called_once()
        timeline_path = Path(report["timeline_json"])
        timeline_path.write_text(timeline_path.read_text() + "\n")
        with (patch.object(timeline, "ALGORITHM_VERSION", -1),
              patch.object(kvt, "cmd_cat_lang", side_effect=AssertionError("Timeline đã có")),
              patch.object(kvt, "cmd_phu_de", wraps=kvt.cmd_phu_de) as subtitles,
              patch.object(kvt, "cmd_xuat", wraps=kvt.cmd_xuat) as export):
            self.assertEqual(kvt.main(["dung", str(config)]), 0)
        subtitles.assert_called_once()
        export.assert_called_once()

    def test_failed_render_does_not_publish(self):
        original_run = kvt.run
        for config in ("outside-xfade", "failed-retry"):
            with self.subTest(config=config):
                attempts = []

                def fail(cmd, **kwargs):
                    if "-filter_complex_script" in cmd:
                        graph = Path(cmd[cmd.index("-filter_complex_script") + 1]).read_text()
                        attempts.append(graph)
                        if config == "failed-retry" and len(attempts) == 1:
                            raise kvt.KvtError("[Parsed_xfade] invalid rate")
                        raise kvt.KvtError("Không ghi được tệp.")
                    return original_run(cmd, **kwargs)

                with patch.object(kvt, "run", side_effect=fail), self.assertRaisesRegex(kvt.KvtError, "Không ghi"):
                    self.cut(config)
                self.assertEqual(len(attempts), 2 if config == "failed-retry" else 1)
                self.assertFalse((self.folder / f"{config}.mp4").exists())
                self.assertFalse((self.folder / f"{config}.timeline.json").exists())

    def test_unverified_candidate_does_not_publish(self):
        original_run = kvt.run

        def wrong_count(cmd, **kwargs):
            measured = original_run(cmd, **kwargs)
            if "-count_frames" in cmd:
                measured.stdout = "1"
            return measured

        with patch.object(kvt, "run", side_effect=wrong_count):
            with self.assertRaisesRegex(kvt.KvtError, "khung thực tế/dự kiến=1/"):
                self.cut("wrong-count")
        self.assertFalse((self.folder / "wrong-count.mp4").exists())
        self.assertFalse((self.folder / "wrong-count.timeline.json").exists())


class TestEventMapping(unittest.TestCase):
    def setUp(self):
        segments = [kvt.Seg(0, 2), kvt.Seg(4, 6)]
        self.fade = timeline.plan(segments, Fraction(30), [6])
        self.straight = timeline.plan(segments, Fraction(30), [0])
        for plan in (self.fade, self.straight):
            plan["trang_thai"] = "da_xac_nhan"

    def test_source_spans_removed_region_and_overlap(self):
        caption = {"loai": "phu_de", "kieu_neo": "theo_nguon", "nguon_us": [1_800_000, 4_200_000]}
        mapped = timeline.map_event(caption, self.fade)
        self.assertEqual([event["moc_ra_khung"] for event in mapped], [[54, 57], [57, 60]])
        self.assertEqual(timeline.map_event({**caption, "nguon_us": [2_000_000, 4_000_000]}, self.fade), [])
        self.assertEqual([item["moc_ra_ms"] for item in timeline.map_event(caption, self.straight)],
                         [[1800, 2000], [2000, 2200]])

    def test_join_and_fixed_anchors(self):
        sfx = {"loai": "sfx", "kieu_neo": "theo_diem_noi", "diem_noi": 0, "offset_khung": [-1, 2]}
        self.assertEqual(timeline.map_event(sfx, self.fade)[0]["moc_ra_khung"], [53, 56])
        self.assertEqual(timeline.map_event(sfx, self.straight)[0]["moc_ra_mau"], [94400, 99200])
        self.assertEqual(timeline.map_event({**sfx, "chi_khi": "fade"}, self.straight), [])
        highlight = {"loai": "diem_nhan", "kieu_neo": "theo_video_xuat", "ra_khung": [58, 64]}
        self.assertEqual(timeline.map_event(highlight, self.fade), timeline.map_event(highlight, self.straight))

    def test_fractional_absolute_conversion_and_duration_diagnostics(self):
        import chuyen_canh

        rate = Fraction(30000, 1001)
        self.assertEqual(timeline.frame_time(30000, rate, 48000), 48048000)
        self.assertEqual(timeline.frame_time(30000, rate, 1000), 1001000)
        with self.assertRaisesRegex(ValueError, "tiếng=3.800000s"):
            chuyen_canh.verify(self.straight, 120, 4.0, 3.8)


class TestQuality(unittest.TestCase):
    def test_loudness_normal_quiet_and_silent(self):
        with tempfile.TemporaryDirectory() as folder:
            for label, expression in (("normal", "0.20*sin(2*PI*440*t)"),
                                      ("quiet", "0.00001*sin(2*PI*440*t)"), ("silent", "0")):
                with self.subTest(label=label):
                    clip = Path(folder) / f"{label}.mp4"
                    ff("-f", "lavfi", "-i", "color=s=1080x1920:r=5:d=3",
                       "-f", "lavfi", "-i", f"aevalsrc={expression}:s=48000:d=3:c=stereo",
                       "-c:v", "libx264", "-preset", "ultrafast", "-c:a", "aac", str(clip))
                    result = kvt.cmd_kiem_tra(argparse.Namespace(input=str(clip), lufs=-14))
                    self.assertEqual(result["dat"], label != "quiet")
                    if label == "silent":
                        self.assertIsNone(result["am_luong_LUFS"])
                        self.assertIsNone(result["dinh_dB"])
                        self.assertTrue(result["canh_bao"])
                    else:
                        self.assertIsNotNone(result["dinh_dB"])
