"""Unit tests for video2images.core.Video2Images."""

import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

from tests._stubs import install_fake_media_modules

install_fake_media_modules()

from video2images.core import Video2Images, _timestamp_folder_name, _uniform_indices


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

    def test_uniform_indices_distribution(self):
        self.assertEqual(_uniform_indices(fps=10, capture_rate=2), {1, 6})
        self.assertEqual(_uniform_indices(fps=4, capture_rate=2), {1, 3})
        self.assertEqual(_uniform_indices(fps=4, capture_rate=4), {1, 2, 3, 4})

    def test_zero_and_negative_capture_rate_raise_without_creating_folder(self):
        for rate in (0, -5):
            with self.assertRaises(ValueError):
                Video2Images(
                    video_filepath=str(self.video_file),
                    capture_rate=rate,
                    out_dir=str(self.out_base),
                )
        self.assertEqual(list(self.out_base.iterdir()), [])

    def test_invalid_sampling_mode_and_zero_pad_raise(self):
        with self.assertRaises(ValueError):
            Video2Images(
                video_filepath=str(self.video_file),
                sampling_mode="random",
                out_dir=str(self.out_base),
            )
        with self.assertRaises(ValueError):
            Video2Images(
                video_filepath=str(self.video_file),
                zero_pad=-1,
                out_dir=str(self.out_base),
            )
        self.assertEqual(list(self.out_base.iterdir()), [])

    def test_missing_video_file_raises_file_not_found(self):
        with self.assertRaises(FileNotFoundError):
            Video2Images(
                video_filepath=str(self.root / "does_not_exist.mp4"),
                out_dir=str(self.out_base),
            )
        self.assertEqual(list(self.out_base.iterdir()), [])

    def test_invalid_video_extension_raises_value_error(self):
        bad_video = self.root / "notes.txt"
        bad_video.write_text("not a video")
        with self.assertRaises(ValueError):
            Video2Images(
                video_filepath=str(bad_video),
                out_dir=str(self.out_base),
            )
        self.assertEqual(list(self.out_base.iterdir()), [])

    def test_invalid_image_format_raises_value_error(self):
        with self.assertRaises(ValueError):
            Video2Images(
                video_filepath=str(self.video_file),
                save_format=".gif",
                out_dir=str(self.out_base),
            )
        self.assertEqual(list(self.out_base.iterdir()), [])

    def test_nonexistent_out_dir_raises_file_not_found(self):
        with self.assertRaises(FileNotFoundError):
            Video2Images(
                video_filepath=str(self.video_file),
                out_dir=str(self.root / "missing_dir"),
            )

    def test_end_time_greater_than_duration_raises_without_creating_folder(self):
        clip = self._mock_clip(duration=5)
        with patch("video2images.core.moviepy.editor.VideoFileClip", return_value=clip):
            with self.assertRaises(ValueError):
                Video2Images(
                    video_filepath=str(self.video_file),
                    end_time=10,
                    out_dir=str(self.out_base),
                    quiet=True,
                )
        clip.close.assert_called_once()
        self.assertEqual(list(self.out_base.iterdir()), [])

    def test_capture_rate_greater_than_fps_raises_and_closes_reader(self):
        clip = self._mock_clip(duration=2)
        reader = FakeVideoReader(frames=[b"f1", b"f2"], fps=2, duration=1.0)
        with patch("video2images.core.moviepy.editor.VideoFileClip", return_value=clip), \
             patch("video2images.core.imageio.get_reader", return_value=reader):
            with self.assertRaises(ValueError):
                Video2Images(
                    video_filepath=str(self.video_file),
                    capture_rate=5,
                    out_dir=str(self.out_base),
                    quiet=True,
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
                quiet=True,
            )

        self.assertEqual(mock_imsave.call_count, 8)
        self.assertEqual(converter.total_frames, 8)
        self.assertEqual(converter.fps, 4)
        self.assertEqual(converter.duration, 2)
        self.assertTrue(reader.closed)
        clip.close.assert_called_once()
        self.assertTrue(converter.out_dir.is_dir())
        self.assertEqual(converter.out_dir.parent, self.out_base)

    def test_extract_uniform_sampling_and_zero_pad(self):
        clip = self._mock_clip(duration=2)
        frames = [f"frame_{i}" for i in range(8)]
        reader = FakeVideoReader(frames=frames, fps=4, duration=2.0)

        with patch("video2images.core.moviepy.editor.VideoFileClip", return_value=clip), \
             patch("video2images.core.imageio.get_reader", return_value=reader), \
             patch("video2images.core.imageio.imsave") as mock_imsave:
            converter = Video2Images(
                video_filepath=str(self.video_file),
                capture_rate=2,
                save_format="png",
                out_dir=str(self.out_base),
                sampling_mode="uniform",
                zero_pad=4,
                quiet=True,
            )

        self.assertEqual(converter.total_frames, 4)
        saved_paths = [Path(call.args[0]).name for call in mock_imsave.call_args_list]
        saved_imgs = [call.kwargs["im"] for call in mock_imsave.call_args_list]
        self.assertEqual(saved_paths, ["0001.png", "0002.png", "0003.png", "0004.png"])
        # For fps=4, capture_rate=2 -> 1st and 3rd frames of each second (0, 2, 4, 6)
        self.assertEqual(saved_imgs, ["frame_0", "frame_2", "frame_4", "frame_6"])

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
                quiet=True,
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
                quiet=True,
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
                quiet=True,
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
                converter = Video2Images(
                    video_filepath=str(self.video_file),
                    quiet=True,
                )
        finally:
            os.chdir(old_cwd)

        self.assertTrue(converter.out_dir.is_dir())
        self.assertEqual(converter.out_dir.parent.resolve(), self.root.resolve())


if __name__ == "__main__":
    unittest.main()
