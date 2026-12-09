"""Helpers for isolating external media dependencies in unit tests."""

import sys
import types
from unittest.mock import MagicMock


def install_fake_media_modules():
    """Ensure imageio, moviepy, and tqdm can be imported even without native installs."""
    if "imageio" not in sys.modules:
        fake_imageio = types.ModuleType("imageio")
        fake_imageio.get_reader = MagicMock()
        fake_imageio.imsave = MagicMock()
        sys.modules["imageio"] = fake_imageio

    if "moviepy" not in sys.modules:
        fake_moviepy = types.ModuleType("moviepy")
        fake_editor = types.ModuleType("moviepy.editor")
        fake_editor.VideoFileClip = MagicMock()
        fake_video = types.ModuleType("moviepy.video")
        fake_io = types.ModuleType("moviepy.video.io")
        fake_ffmpeg = types.ModuleType("moviepy.video.io.ffmpeg_tools")
        fake_ffmpeg.ffmpeg_extract_subclip = MagicMock()

        fake_moviepy.editor = fake_editor
        fake_moviepy.video = fake_video
        fake_video.io = fake_io
        fake_io.ffmpeg_tools = fake_ffmpeg

        sys.modules["moviepy"] = fake_moviepy
        sys.modules["moviepy.editor"] = fake_editor
        sys.modules["moviepy.video"] = fake_video
        sys.modules["moviepy.video.io"] = fake_io
        sys.modules["moviepy.video.io.ffmpeg_tools"] = fake_ffmpeg

    if "tqdm" not in sys.modules:
        fake_tqdm = types.ModuleType("tqdm")
        fake_tqdm.tqdm = lambda iterable, **kwargs: iterable
        sys.modules["tqdm"] = fake_tqdm
