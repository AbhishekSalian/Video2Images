"""Helpers for isolating external media dependencies in unit tests."""

import importlib.util
import sys
import types
from unittest.mock import MagicMock


def _has_real_module(name: str) -> bool:
    mod = sys.modules.get(name)
    if mod is not None:
        return not getattr(mod, "_video2images_test_stub", False)
    return importlib.util.find_spec(name) is not None


def has_real_media_deps() -> bool:
    """Return True if real imageio, moviepy, and tqdm are installed."""
    return all(_has_real_module(pkg) for pkg in ("imageio", "moviepy", "tqdm"))


def install_fake_media_modules():
    """Install lightweight stubs only when the real packages are not installed."""
    if not _has_real_module("imageio") and "imageio" not in sys.modules:
        fake_imageio = types.ModuleType("imageio")
        fake_imageio._video2images_test_stub = True
        fake_imageio.get_reader = MagicMock()
        fake_imageio.imsave = MagicMock()
        sys.modules["imageio"] = fake_imageio

    if not _has_real_module("moviepy") and "moviepy" not in sys.modules:
        fake_moviepy = types.ModuleType("moviepy")
        fake_moviepy._video2images_test_stub = True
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

    if not _has_real_module("tqdm") and "tqdm" not in sys.modules:
        fake_tqdm = types.ModuleType("tqdm")
        fake_tqdm._video2images_test_stub = True
        fake_tqdm.tqdm = lambda iterable, **kwargs: iterable
        sys.modules["tqdm"] = fake_tqdm
