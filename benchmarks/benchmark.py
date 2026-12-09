"""Reproducible performance benchmarks for Video2Images across resolutions and scale."""

import platform
import tempfile
import time
from pathlib import Path

import imageio
import numpy as np

from video2images import Video2Images


def _make_video(path: Path, width: int, height: int, fps: int, seconds: int) -> None:
    writer = imageio.get_writer(str(path), fps=fps)
    try:
        base = np.zeros((height, width, 3), dtype=np.uint8)
        for i in range(fps * seconds):
            base[:, :, 0] = (i * 7) % 255
            base[:, :, 1] = (i * 13) % 255
            base[:, :, 2] = (i * 19) % 255
            writer.append_data(base)
    finally:
        writer.close()


def run_benchmarks() -> None:
    print(f"Environment: Python {platform.python_version()} | {platform.system()} {platform.machine()}\n")

    configs = [
        ("480p (854x480)", 854, 480, 30, 10),
        ("720p (1280x720)", 1280, 720, 30, 10),
        ("1080p (1920x1080)", 1920, 1080, 30, 10),
        ("4K (3840x2160)", 3840, 2160, 30, 5),
    ]

    print("| Resolution | Duration | Mode | Format | Frames Saved | Time (s) | Throughput |")
    print("|---|---:|---|---|---:|---:|---:|")

    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        out = root / "out"
        out.mkdir()

        for label, w, h, fps, secs in configs:
            vpath = root / f"vid_{w}x{h}.mp4"
            _make_video(vpath, w, h, fps, secs)

            cases = [
                ("All frames (30 fps)", ".jpg", dict(capture_rate=None, save_format=".jpg", sampling_mode="first", workers=1)),
                ("All frames (30 fps, 4 workers)", ".jpg", dict(capture_rate=None, save_format=".jpg", sampling_mode="first", workers=4)),
                ("5 fps uniform", ".jpg", dict(capture_rate=5, save_format=".jpg", sampling_mode="uniform", workers=1)),
                ("5 fps uniform (4 workers)", ".png", dict(capture_rate=5, save_format=".png", sampling_mode="uniform", workers=4)),
            ]

            for mode_label, fmt, kwargs in cases:
                t0 = time.perf_counter()
                conv = Video2Images(
                    video_filepath=str(vpath),
                    out_dir=str(out),
                    quiet=True,
                    **kwargs,
                )
                elapsed = time.perf_counter() - t0
                throughput = conv.total_frames / elapsed if elapsed > 0 else 0.0
                print(
                    f"| {label} | {secs}s | {mode_label} | `{fmt}` | "
                    f"{conv.total_frames} | {elapsed:.2f}s | **{throughput:.1f} frames/s** |"
                )


if __name__ == "__main__":
    run_benchmarks()
