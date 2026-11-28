"""Tests for strict fallback and interrupted cut publication."""
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import test_timeline
from test_mo_rong import kvt
import chuyen_canh

GENERIC = "[Parsed_xfade_10 @ 0x123] Failed to configure output pad"
CAUSE = "[Parsed_xfade_10 @ 0x123] current rate of 1/0 is invalid"
MISSING = "No such filter: 'xfade'"


class TestRenderPublish(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.fixture = test_timeline.TestTimeline()
        cls.fixture.setUpClass()
        cls.addClassCleanup(cls.fixture.doClassCleanups)

    def attempt(self, name, stderr, fade=True, fail_retry=False):
        original_run = kvt.run
        attempts = []

        def render(cmd, **kwargs):
            if "-filter_complex_script" in cmd:
                graph = Path(cmd[cmd.index("-filter_complex_script") + 1]).read_text()
                attempts.append("xfade=" in graph)
                if len(attempts) == 1 or fail_retry:
                    raise kvt.KvtError(stderr)
            return original_run(cmd, **kwargs)

        original_plan = kvt.cmd_cat_lang

        def cut(args):
            if not fade:
                args.chuyen_mo = 0
            return original_plan(args)

        with patch.object(kvt, "run", side_effect=render), patch.object(kvt, "cmd_cat_lang", side_effect=cut):
            try:
                _, _, result = self.fixture.cut(name)
            except kvt.KvtError:
                return attempts, None
        return attempts, result

    def test_specific_xfade_errors_retry_once(self):
        for log, reason in ((GENERIC + "\n" + CAUSE, CAUSE), (MISSING, MISSING)):
            with self.subTest(log=log):
                attempts, result = self.attempt("recover", log)
                self.assertEqual(attempts, [True, False])
                self.assertEqual(result["ly_do_fallback"], reason)
        self.assertEqual(self.attempt("retry-fails", CAUSE, fail_retry=True), ([True, False], None))

    def test_unrelated_logs_and_straight_plan_do_not_retry(self):
        for log, fade in (("Encoder failed", True), ("[job_xfade] failed", True),
                          ("[Parsed_xfade_10] selected", True), (CAUSE, False)):
            with self.subTest(log=log, fade=fade):
                self.assertEqual(self.attempt("no-retry", log, fade), ([fade], None))

    def project(self, folder):
        script = folder / "script.txt"
        script.write_text("cuối", encoding="utf-8")
        config = folder / "project.json"
        config.write_text(json.dumps({
            "video": str(self.fixture.video),
            "kich_ban": {"che_do": "co_san", "tep": script.name,
                         "transcript_json": str(self.fixture.transcript)},
            "phu_de": False,
            "cat_lang_tham_so": {"che_do": "am-luong", "giu_dong_tac": False},
        }), encoding="utf-8")
        work = folder / "lam-viec"
        return config, work / "trang-thai.json", tuple(work / ("03-cat-lang" + suffix)
                 for suffix in (".mp4", ".timeline.json", ".remap.words.json"))

    def run_project(self, config):
        with (patch.object(kvt, "detect_silence_auto", return_value=([], -40)),
              patch.object(kvt, "cmd_xuat", side_effect=RuntimeError("stop after cut"))):
            return kvt.main(["dung", str(config)])

    def test_interrupt_replacements_invalidates_cache_and_next_run_repairs(self):
        for failed_index in (1, 2):
            with self.subTest(failed_index=failed_index), tempfile.TemporaryDirectory() as temp:
                config, state, targets = self.project(Path(temp))
                self.run_project(config)
                self.assertIn("cat-lang", json.loads(state.read_text()))
                original = os.replace

                def replace(src, dst):
                    if Path(dst) == targets[failed_index]:
                        raise OSError("simulated interruption")
                    return original(src, dst)

                with (patch("timeline.ALGORITHM_VERSION", -1),
                      patch.object(chuyen_canh.os, "replace", side_effect=replace)):
                    self.assertEqual(self.run_project(config), 1)
                self.assertNotIn("cat-lang", json.loads(state.read_text()))
                with patch.object(kvt, "cmd_cat_lang", wraps=kvt.cmd_cat_lang) as rerun:
                    self.run_project(config)
                rerun.assert_called_once()
                completed = json.loads(state.read_text())["cat-lang"]
                self.assertEqual(completed["ra"], list(map(str, targets)))
                self.assertTrue(all(target.stat().st_size for target in targets))

    def test_preflight_failure_preserves_previous_bundle_and_cache(self):
        with tempfile.TemporaryDirectory() as temp:
            config, state, targets = self.project(Path(temp))
            self.run_project(config)
            old = [path.read_bytes() for path in (*targets, state)]
            verify = chuyen_canh.verify
            for invalid_audio in (float("nan"), float("inf"), 9):
                def invalid(plan, frames, video, audio):
                    return verify(plan, frames, video, invalid_audio)

                with (patch("timeline.ALGORITHM_VERSION", -1),
                      patch.object(chuyen_canh, "verify", side_effect=invalid)):
                    self.assertEqual(self.run_project(config), 1)
                self.assertEqual([path.read_bytes() for path in (*targets, state)], old)

            with (patch("timeline.ALGORITHM_VERSION", -1),
                  patch.object(test_timeline.timeline, "remap_words", return_value=[
                      {"s": 0, "e": 99, "words": []}
                  ])):
                self.assertEqual(self.run_project(config), 1)
            self.assertEqual([path.read_bytes() for path in (*targets, state)], old)
