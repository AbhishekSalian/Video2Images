"""Tests for the command-line interface."""

import unittest
from unittest.mock import patch

from tests._stubs import install_fake_media_modules

install_fake_media_modules()

from video2images import cli


class TestCLI(unittest.TestCase):
    def test_parser_requires_video_filepath(self):
        parser = cli.build_parser()
        with self.assertRaises(SystemExit):
            parser.parse_args([])

    def test_parser_defaults(self):
        parser = cli.build_parser()
        args = parser.parse_args(["--video_filepath", "sample.mp4"])
        self.assertEqual(args.video_filepath, "sample.mp4")
        self.assertIsNone(args.start_time)
        self.assertIsNone(args.end_time)
        self.assertIsNone(args.capture_rate)
        self.assertEqual(args.save_format, ".jpg")
        self.assertIsNone(args.out_dir)
        self.assertEqual(args.sampling_mode, "first")
        self.assertEqual(args.zero_pad, 0)
        self.assertFalse(args.quiet)
        self.assertEqual(args.workers, 1)

    def test_parser_all_arguments(self):
        parser = cli.build_parser()
        args = parser.parse_args(
            [
                "--video_filepath",
                "clip.mkv",
                "--start_time",
                "10",
                "--end_time",
                "60",
                "--capture_rate",
                "5",
                "--save_format",
                ".png",
                "--out_dir",
                "/tmp/out",
                "--sampling_mode",
                "uniform",
                "--zero_pad",
                "6",
                "--quiet",
            ]
        )
        self.assertEqual(args.video_filepath, "clip.mkv")
        self.assertEqual(args.start_time, 10)
        self.assertEqual(args.end_time, 60)
        self.assertEqual(args.capture_rate, 5)
        self.assertEqual(args.save_format, ".png")
        self.assertEqual(args.out_dir, "/tmp/out")
        self.assertEqual(args.sampling_mode, "uniform")
        self.assertEqual(args.zero_pad, 6)
        self.assertTrue(args.quiet)

    def test_main_invokes_video2images(self):
        with patch("video2images.cli.Video2Images") as mock_v2i:
            cli.main(
                [
                    "--video_filepath",
                    "demo.mp4",
                    "--start_time",
                    "2",
                    "--end_time",
                    "8",
                    "--capture_rate",
                    "4",
                    "--save_format",
                    ".png",
                    "--out_dir",
                    "out",
                    "--sampling_mode",
                    "uniform",
                    "--zero_pad",
                    "4",
                    "--quiet",
                    "--workers",
                    "4",
                ]
            )
        mock_v2i.assert_called_once_with(
            video_filepath="demo.mp4",
            start_time=2,
            end_time=8,
            capture_rate=4,
            save_format=".png",
            out_dir="out",
            sampling_mode="uniform",
            zero_pad=4,
            quiet=True,
            workers=4,
        )

    def test_main_converts_validation_errors_to_system_exit(self):
        with patch("video2images.cli.Video2Images", side_effect=ValueError("bad input")):
            with self.assertRaises(SystemExit) as ctx:
                cli.main(["--video_filepath", "demo.mp4"])
        self.assertIn("bad input", str(ctx.exception))


if __name__ == "__main__":
    unittest.main()
