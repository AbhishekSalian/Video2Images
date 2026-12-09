"""Unit tests for video2images.core.Video2Images."""

import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

from tests._stubs import install_fake_media_modules

install_fake_media_modules()

from video2images.core import Video2Images, _timestamp_folder_name


class FakeVideoReader:
    """Minimal iterable reader mimicking imageio.get_reader."""

    def __init__(self, frames, fps=4, duration=2.0):
        self._frames = list(frames)
        self._meta = {"fps": fps, "duration": duration}
        self.closed = False

    def get_meta_data(self):
        return self._meta

    def __iter__(self):
        return iter(self._frames)

    def close(self):
        self.closed = True


class TestVideo2ImagesCore(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.out_base = self.root / "output"
        self.out_base.mkdir()
        self.video_file = self.root / "sample.mp4"
        self.video_file.write_bytes(b"fake video data")

    def tearDown(self):
        self.tmp.cleanup()

    def _mock_clip(self, duration=10):
        clip = MagicMock()
        clip.duration = duration
        return clip

    def test_timestamp_folder_name_format(self):
        name = _timestamp_folder_name()
        self.assertTrue(name.startswith("frames_folder_"))
        self.assertNotIn(" ", name)

    def test_zero_capture_rate_exits(self):
        with self.assertRaises(SystemExit):
            Video2Images(
                video_filepath=str(self.video_file),
                capture_rate=0,
                out_dir=str(self.out_base),
            )

    def test_negative_capture_rate_exits(self):
        with self.assertRaises(SystemExit):
            Video2Images(
                video_filepath=str(self.video_file),
                capture_rate=-5,
                out_dir=str(self.out_base),
            )

    def test_missing_video_file_exits(self):
        with self.assertRaises(SystemExit):
            Video2Images(
                video_filepath=str(self.root / "does_not_exist.mp4"),
                out_dir=str(self.out_base),
            )

    def test_invalid_video_extension_exits(self):
        bad_video = self.root / "notes.txt"
        bad_video.write_text("not a video")
        with self.assertRaises(SystemExit):
            Video2Images(
                video_filepath=str(bad_video),
                out_dir=str(self.out_base),
            )

    def test_invalid_image_format_exits(self):
        with self.assertRaises(SystemExit):
            Video2Images(
                video_filepath=str(self.video_file),
                save_format=".gif",
                out_dir=str(self.out_base),
            )

    def test_nonexistent_out_dir_exits(self):
        with self.assertRaises(SystemExit):
            Video2Images(
                video_filepath=str(self.video_file),
                out_dir=str(self.root / "missing_dir"),
            )

    def test_end_time_greater_than_duration_exits(self):
        clip = self._mock_clip(duration=5)
        with patch("video2images.core.moviepy.editor.VideoFileClip", return_value=clip):
            with self.assertRaises(SystemExit):
                Video2Images(
                    video_filepath=str(self.video_file),
                    end_time=10,
                    out_dir=str(self.out_base),
                )
        clip.close.assert_called_once()

    def test_capture_rate_greater_than_fps_exits_and_closes_reader(self):
        clip = self._mock_clip(duration=2)
        reader = FakeVideoReader(frames=[b"f1", b"f2"], fps=2, duration=1.0)
        with patch("video2images.core.moviepy.editor.VideoFileClip", return_value=clip), \
             patch("video2images.core.imageio.get_reader", return_value=reader):
            with self.assertRaises(SystemExit):
                Video2Images(
                    video_filepath=str(self.video_file),
                    capture_rate=5,
                    out_dir=str(self.out_base),
                )
        self.assertTrue(reader.closed)

    def test_extract_all_frames_default_capture_rate(self):
        clip = self._mock_clip(duration=2)
        frames = [f"frame_{i}" for i in range(8)]
        reader = FakeVideoReader(frames=frames, fps=4, duration=2.0)

        with patch("video2images.core.moviepy.editor.VideoFileClip", return_value=clip), \
             patch("video2images.core.imageio.get_reader", return_value=reader), \
             patch("video2images.core.imageio.imsave") as mock_imsave:
            converter = Video2Images(
                video_filepath=str(self.video_file),
                out_dir=str(self.out_base),
            )

        self.assertEqual(mock_imsave.call_count, 8)
        self.assertTrue(reader.closed)
        clip.close.assert_called_once()
        self.assertTrue(converter.out_dir.is_dir())
        self.assertEqual(converter.out_dir.parent, self.out_base)

    def test_extract_limited_capture_rate(self):
        clip = self._mock_clip(duration=2)
        frames = [f"frame_{i}" for i in range(8)]
        reader = FakeVideoReader(frames=frames, fps=4, duration=2.0)

        with patch("video2images.core.moviepy.editor.VideoFileClip", return_value=clip), \
             patch("video2images.core.imageio.get_reader", return_value=reader), \
             patch("video2images.core.imageio.imsave") as mock_imsave:
            Video2Images(
                video_filepath=str(self.video_file),
                capture_rate=2,
                save_format="png",
                out_dir=str(self.out_base),
            )

        # 2 seconds * 2 frames/sec = 4 saved frames
        self.assertEqual(mock_imsave.call_count, 4)
        saved_paths = [call.args[0] for call in mock_imsave.call_args_list]
        self.assertTrue(all(p.endswith(".png") for p in saved_paths))
        self.assertEqual(
            [Path(p).name for p in saved_paths],
            ["1.png", "2.png", "3.png", "4.png"],
        )

    def test_uppercase_video_extension_supported(self):
        upper_video = self.root / "CLIP.MP4"
        upper_video.write_bytes(b"fake video data")
        clip = self._mock_clip(duration=1)
        reader = FakeVideoReader(frames=["f1", "f2"], fps=2, duration=1.0)

        with patch("video2images.core.moviepy.editor.VideoFileClip", return_value=clip), \
             patch("video2images.core.imageio.get_reader", return_value=reader), \
             patch("video2images.core.imageio.imsave") as mock_imsave:
            Video2Images(
                video_filepath=str(upper_video),
                out_dir=str(self.out_base),
            )

        self.assertEqual(mock_imsave.call_count, 2)

    def test_subclip_extraction_with_start_and_end_time(self):
        clip = self._mock_clip(duration=20)
        reader = FakeVideoReader(frames=["f1", "f2"], fps=2, duration=1.0)

        with patch("video2images.core.moviepy.editor.VideoFileClip", return_value=clip), \
             patch("video2images.core.ffmpeg_extract_subclip") as mock_subclip, \
             patch("video2images.core.imageio.get_reader", return_value=reader), \
             patch("video2images.core.imageio.imsave"):
            converter = Video2Images(
                video_filepath=str(self.video_file),
                start_time=5,
                end_time=10,
                out_dir=str(self.out_base),
            )

        expected_cut = converter.out_dir / "sample_cut.mp4"
        mock_subclip.assert_called_once_with(
            str(self.video_file),
            5,
            10,
            targetname=str(expected_cut),
        )
        self.assertEqual(converter.video_filepath, expected_cut)

    def test_subclip_defaults_start_to_zero_when_only_end_time_given(self):
        clip = self._mock_clip(duration=20)
        reader = FakeVideoReader(frames=["f1"], fps=1, duration=1.0)

        with patch("video2images.core.moviepy.editor.VideoFileClip", return_value=clip), \
             patch("video2images.core.ffmpeg_extract_subclip") as mock_subclip, \
             patch("video2images.core.imageio.get_reader", return_value=reader), \
             patch("video2images.core.imageio.imsave"):
            Video2Images(
                video_filepath=str(self.video_file),
                end_time=8,
                out_dir=str(self.out_base),
            )

        self.assertEqual(mock_subclip.call_args.args[1], 0)
        self.assertEqual(mock_subclip.call_args.args[2], 8)

    def test_default_out_dir_creates_folder_in_cwd(self):
        clip = self._mock_clip(duration=1)
        reader = FakeVideoReader(frames=["f1"], fps=1, duration=1.0)
        old_cwd = os.getcwd()
        try:
            os.chdir(self.root)
            with patch("video2images.core.moviepy.editor.VideoFileClip", return_value=clip), \
                 patch("video2images.core.imageio.get_reader", return_value=reader), \
                 patch("video2images.core.imageio.imsave"):
                converter = Video2Images(video_filepath=str(self.video_file))
        finally:
            os.chdir(old_cwd)

        self.assertTrue(converter.out_dir.is_dir())
        self.assertEqual(converter.out_dir.parent.resolve(), self.root.resolve())


if __name__ == "__main__":
    unittest.main()
