"""Tests for package structure, exports, and constants."""

import unittest

from tests._stubs import install_fake_media_modules

install_fake_media_modules()

import video2images
from video2images.constants import IMAGE_EXTENSIONS, VIDEO_EXTENSIONS
from video2images.core import Video2Images as CoreVideo2Images
from video2images.video2images import Video2Images as LegacyVideo2Images


class TestPackageAndConstants(unittest.TestCase):
    def test_public_exports(self):
        self.assertIs(video2images.Video2Images, CoreVideo2Images)
        self.assertIs(LegacyVideo2Images, CoreVideo2Images)
        self.assertIsInstance(video2images.__version__, str)
        self.assertTrue(len(video2images.__version__) > 0)

    def test_video_extensions(self):
        expected = {"mov", "avi", "mpg", "mpeg", "mp4", "mkv", "wmv"}
        self.assertEqual(VIDEO_EXTENSIONS, expected)

    def test_image_extensions(self):
        expected = {".jpg", ".png", ".jpeg", ".bmp", ".tiff", ".tif", ".dicom", ".dcm"}
        self.assertEqual(IMAGE_EXTENSIONS, expected)


if __name__ == "__main__":
    unittest.main()
