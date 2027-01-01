import os
import tempfile
import unittest
from unittest.mock import patch

from rotocanvas.ffmpegtime import FFMPEGTime
from rotocanvas.rcsource import RCSource, settings


class TestFFMPEGTime(unittest.TestCase):
    def test_fractional_frame_boundaries(self):
        for fps, frame in (("30000/1001", 30), ("60000/1001", 60),
                           ("24000/1001", 24)):
            for stamp, expected in (("1.000999", frame - 1),
                                    ("00:00:01.001", frame),
                                    ("1.001001", frame)):
                with self.subTest(fps=fps, stamp=stamp):
                    actual = FFMPEGTime(stamp, fps).getFrameNumber()
                    self.assertIsInstance(actual, int)
                    self.assertEqual(actual, expected)

    def test_seek_near_the_start(self):
        self.assertEqual(FFMPEGTime("0.01", "30000/1001").getSeekSeconds(),
                         0.0)
        with self.assertRaises(ValueError):
            FFMPEGTime("-1", "30000/1001").getSeekSeconds()

    def test_change_rate(self):
        timestamp = FFMPEGTime("00:16:41", 25)
        self.assertEqual(timestamp.getFrameNumber(), 25025)
        timestamp.setFPS("30000/1001")
        self.assertEqual(timestamp.getFrameNumber(), 30000)
        self.assertEqual(timestamp.fps, "30000/1001")
        timestamp.setFPS("60000/1001")
        self.assertEqual(timestamp.getFrameNumber(), 60000)

    def test_decimal_seconds_and_rates(self):
        self.assertEqual(FFMPEGTime("0.29", 100).getFrameNumber(), 29)
        self.assertEqual(FFMPEGTime("1:00:00", 29.97).getFrameNumber(), 107892)
        self.assertEqual(FFMPEGTime("1:00.5", "24").getFrameNumber(), 1452)

    def test_malformed_rates(self):
        for rate in ("30000/", "1/0", "1/2/3", "abc", "0", -1):
            with self.subTest(rate=rate):
                with self.assertRaises(ValueError):
                    FFMPEGTime("1", rate)


class TestVideoFrameSelection(unittest.TestCase):
    def test_decimal_property(self):
        for fps, value in (("30000/1001", 30000 / 1001),
                           ("29.97", 29.97), ("25", 25.0)):
            source = RCSource("video.mp4", fps)
            self.assertIsInstance(source.fpsStrDecimal, float)
            self.assertEqual(source.fpsStrDecimal, value)

    @patch.object(settings, "scalingModels", [])
    @patch.object(settings, "assertOpenCV")
    @patch("rotocanvas.rcsource.subprocess.check_output")
    def test_video_timecodes_select_the_numbered_frame(self, run, _check):
        def extract(command):
            with open(command[-1], "wb") as output:
                output.write(b"frame")

        run.side_effect = extract
        with tempfile.TemporaryDirectory() as directory:
            path = os.path.join(directory, "my video.mp4")
            source = RCSource(path, "30000/1001")
            source.superResolutionAI(onlyTimes=["1.000", "1.001"],
                                     outFmt="png")
            self.assertEqual(run.call_count, 2)
            for call, frame in zip(run.call_args_list, (29, 30)):
                args = call[0][0]
                self.assertEqual(args[args.index("-i") + 1], path)
                self.assertLess(args.index("-ss"), args.index("-i"))
                seek = float(args[args.index("-ss") + 1])
                self.assertGreater(seek, (frame - 1) * 1001 / 30000)
                self.assertLess(seek, frame * 1001 / 30000)
                name = "{:06d}.png".format(frame)
                original = os.path.join(directory, "my video_png",
                                        "originals", name)
                self.assertTrue(os.path.isfile(original))
