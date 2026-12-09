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
    """Return True if real imageio, imageio_ffmpeg, and tqdm are installed."""
    return all(_has_real_module(pkg) for pkg in ("imageio", "imageio_ffmpeg", "tqdm"))


def install_fake_media_modules():
    """Install lightweight stubs only when the real packages are not installed."""
    if not _has_real_module("imageio") and "imageio" not in sys.modules:
        fake_imageio = types.ModuleType("imageio")
        fake_imageio._video2images_test_stub = True
        fake_imageio.get_reader = MagicMock()
        fake_imageio.imsave = MagicMock()
        sys.modules["imageio"] = fake_imageio

    if not _has_real_module("imageio_ffmpeg") and "imageio_ffmpeg" not in sys.modules:
        fake_ffmpeg = types.ModuleType("imageio_ffmpeg")
        fake_ffmpeg._video2images_test_stub = True
        fake_ffmpeg.get_ffmpeg_exe = MagicMock(return_value="ffmpeg")
        sys.modules["imageio_ffmpeg"] = fake_ffmpeg

    if not _has_real_module("tqdm") and "tqdm" not in sys.modules:
        fake_tqdm = types.ModuleType("tqdm")
        fake_tqdm._video2images_test_stub = True
        fake_tqdm.tqdm = lambda iterable, **kwargs: iterable
        sys.modules["tqdm"] = fake_tqdm
