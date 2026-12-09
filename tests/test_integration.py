"""End-to-end integration tests using a generated sample MP4 video."""

import tempfile
import unittest
from pathlib import Path

from tests._stubs import has_real_media_deps

HAS_DEPS = has_real_media_deps()

if HAS_DEPS:
    import imageio
    import numpy as np
    from video2images import Video2Images


def _create_sample_video(path: Path, fps: int = 4, duration_sec: int = 2) -> None:
    """Generate a tiny solid-color MP4 video for integration testing."""
    writer = imageio.get_writer(str(path), fps=fps)
    try:
        total_frames = fps * duration_sec
        for i in range(total_frames):
            frame = np.full((64, 64, 3), fill_value=(i * 30) % 255, dtype=np.uint8)
            writer.append_data(frame)
    finally:
        writer.close()


@unittest.skipUnless(HAS_DEPS, "Requires real imageio, imageio-ffmpeg, and tqdm installed")
class TestVideo2ImagesIntegration(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.out_base = self.root / "output"
        self.out_base.mkdir()
        self.video_path = self.root / "sample.mp4"
        _create_sample_video(self.video_path, fps=4, duration_sec=2)

    def tearDown(self):
        self.tmp.cleanup()

    def test_end_to_end_extract_frames_jpg(self):
        converter = Video2Images(
            video_filepath=str(self.video_path),
            capture_rate=2,
            save_format=".jpg",
            out_dir=str(self.out_base),
            quiet=True,
        )
        images = sorted(converter.out_dir.glob("*.jpg"))
        self.assertGreaterEqual(len(images), 2)
        self.assertEqual(converter.total_frames, len(images))
        first_img = imageio.imread(str(images[0]))
        self.assertEqual(first_img.shape[:2], (64, 64))

    def test_end_to_end_uniform_sampling_and_zero_pad_png(self):
        converter = Video2Images(
            video_filepath=str(self.video_path),
            capture_rate=2,
            save_format=".png",
            out_dir=str(self.out_base),
            sampling_mode="uniform",
            zero_pad=4,
            quiet=True,
        )
        images = sorted(converter.out_dir.glob("*.png"))
        self.assertGreaterEqual(len(images), 2)
        self.assertEqual(images[0].name, "0001.png")
        first_img = imageio.imread(str(images[0]))
        self.assertEqual(first_img.shape[:2], (64, 64))


if __name__ == "__main__":
    unittest.main()
