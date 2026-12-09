"""Convert video files to image frames with optional clipping and capture rate."""

from concurrent.futures import ThreadPoolExecutor
from datetime import datetime as dt
from pathlib import Path
import subprocess

import imageio
import imageio_ffmpeg
from tqdm import tqdm

from video2images.constants import IMAGE_EXTENSIONS, VIDEO_EXTENSIONS

VALID_SAMPLING_MODES = frozenset({"first", "uniform"})


def _timestamp_folder_name() -> str:
    return "frames_folder_" + dt.now().strftime("%Y-%m-%d_%H-%M-%S")


def _uniform_indices(fps: int, capture_rate: int) -> set:
    """Return 1-based frame indices evenly distributed across 1..fps."""
    if capture_rate >= fps:
        return set(range(1, fps + 1))
    return {int(i * fps / capture_rate) + 1 for i in range(capture_rate)}


def _extract_subclip_ffmpeg(
    source: Path, start_time: int, end_time: int, target: Path
) -> None:
    """Extract a subclip using the bundled FFmpeg binary (no moviepy required)."""
    ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()
    cmd = [
        ffmpeg_exe,
        "-y",
        "-ss",
        str(start_time),
        "-to",
        str(end_time),
        "-i",
        str(source),
        "-c",
        "copy",
        str(target),
    ]
    subprocess.run(
        cmd,
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )


class Video2Images:

    def __init__(
        self,
        video_filepath,
        start_time=None,
        end_time=None,
        capture_rate=None,
        save_format=".jpg",
        out_dir=None,
        sampling_mode="first",
        zero_pad=0,
        quiet=False,
        workers=1,
    ):
        """
        Args:
            video_filepath (str | Path): Source path of the video.
            start_time (int, optional): Start time in seconds. Default 0.
            end_time (int, optional): End time in seconds. Default full duration.
            capture_rate (int, optional): Frames to capture per second. Default native FPS.
            save_format (str, optional): Output image extension. Default ``.jpg``.
            out_dir (str | Path, optional): Output directory. Default subdirectory in CWD.
            sampling_mode (str, optional): ``"first"`` (first N frames/sec) or
                ``"uniform"`` (evenly spaced across each second). Default ``"first"``.
            zero_pad (int, optional): Zero-padding width for frame filenames (e.g. ``6`` ->
                ``000001.jpg``). Default ``0`` (no padding).
            quiet (bool, optional): Suppress console output and progress bar. Default ``False``.
            workers (int, optional): Number of worker threads for parallel image saving.
                Default ``1`` (sequential). Values ``> 1`` speed up high-res/PNG exports.
        """
        self.video_filepath = Path(video_filepath)
        self.start_time = start_time
        self.end_time = end_time
        self.capture_rate = capture_rate
        self.save_format = (
            save_format if save_format.startswith(".") else f".{save_format}"
        )
        self.sampling_mode = sampling_mode
        self.zero_pad = zero_pad
        self.quiet = quiet
        self.workers = workers
        self.total_frames = 0
        self.fps = None
        self.duration = None

        # Validate inputs before creating any output directories
        if capture_rate is not None and capture_rate <= 0:
            raise ValueError("Capture Frame Capture Rate cannot be <= 0")

        if sampling_mode not in VALID_SAMPLING_MODES:
            raise ValueError(
                f"sampling_mode must be one of {sorted(VALID_SAMPLING_MODES)}"
            )

        if zero_pad < 0:
            raise ValueError("zero_pad cannot be negative")

        if workers < 1:
            raise ValueError("workers must be >= 1")

        if not self.video_filepath.is_file():
            raise FileNotFoundError(
                f"Input video file does not exist or is not a file: {self.video_filepath}"
            )

        file_extension = self._video_extension(self.video_filepath)
        if file_extension not in VIDEO_EXTENSIONS:
            raise ValueError(
                f"Input a Valid Video File (got '.{file_extension}')"
            )

        if self.save_format.lower() not in IMAGE_EXTENSIONS:
            raise ValueError(
                f"Input a valid image format (got '{self.save_format}')"
            )

        if out_dir is not None and not Path(out_dir).is_dir():
            raise FileNotFoundError(
                f"Output directory does not exist! Please check the output path: {out_dir}"
            )

        video_duration, vformat = self._get_duration()
        self.duration = video_duration
        self._log(
            " Video Duration is "
            + f"\033[1;33m{vformat[0]}hr: {vformat[1]}min: {vformat[2]}sec \033[00m"
        )

        if self.end_time is not None and self.end_time > video_duration:
            raise ValueError("End time is greater than total duration of video")

        self.out_dir = self._create_output_dir(out_dir)

        if self.start_time is not None or self.end_time is not None:
            if self.start_time is None:
                self.start_time = 0
            elif self.end_time is None:
                self.end_time = video_duration

            cut_name = (
                f"{self.video_filepath.stem}_cut{self.video_filepath.suffix}"
            )
            cut_path = self.out_dir / cut_name
            _extract_subclip_ffmpeg(
                self.video_filepath,
                self.start_time,
                self.end_time,
                cut_path,
            )
            self.video_filepath = cut_path

        self._extract_frames()

    def _log(self, message: str) -> None:
        if not self.quiet:
            print(message)

    def _create_output_dir(self, out_dir) -> Path:
        folder_name = _timestamp_folder_name()
        if out_dir is None:
            target = Path.cwd() / folder_name
            target.mkdir(parents=True, exist_ok=True)
            self._log(f"\033[1;36m -> Making directory in {target} \033[00m")
            return target

        target = Path(out_dir) / folder_name
        target.mkdir(parents=True, exist_ok=True)
        return target

    @staticmethod
    def _video_extension(path: Path) -> str:
        return path.suffix.lstrip(".").lower()

    def _get_duration(self):
        reader = imageio.get_reader(str(self.video_filepath))
        try:
            meta = reader.get_meta_data()
            video_duration = int(meta["duration"])
        finally:
            reader.close()

        seconds = video_duration
        hours = seconds // 3600
        seconds %= 3600
        mins = seconds // 60
        seconds %= 60
        return video_duration, [hours, mins, seconds]

    def _format_filename(self, image_count: int) -> str:
        if self.zero_pad > 0:
            return f"{image_count:0{self.zero_pad}d}{self.save_format}"
        return f"{image_count}{self.save_format}"

    def _extract_frames(self):
        video_reader = imageio.get_reader(str(self.video_filepath))
        meta_data = video_reader.get_meta_data()
        fps = int(meta_data["fps"])
        self.fps = fps

        self._log(f" The input Video FPS is {fps} frames/sec")

        if self.capture_rate is None:
            self._log(
                f" Capture rate is default FPS of input video i.e {fps} frames/sec"
            )
            capture_rate = fps
        else:
            self._log(f" Capture rate is {self.capture_rate} frames/sec")
            capture_rate = self.capture_rate
            if capture_rate > fps:
                video_reader.close()
                raise ValueError(
                    "Capture rate cannot be greater than maximum FPS of input video"
                )

        duration = meta_data["duration"]
        image_count = 1
        counter = 0
        selected_indices = (
            _uniform_indices(fps, capture_rate)
            if self.sampling_mode == "uniform"
            else set(range(1, capture_rate + 1))
        )

        try:
            if self.workers > 1:
                futures = []
                with ThreadPoolExecutor(max_workers=self.workers) as pool:
                    for _, img in tqdm(
                        enumerate(video_reader),
                        desc="\033[1;37m Capturing Frames... \033[00m",
                        unit="iter",
                        total=int(round(duration) * meta_data["fps"]),
                        disable=self.quiet,
                    ):
                        counter += 1
                        if counter in selected_indices:
                            out_path = self.out_dir / self._format_filename(image_count)
                            futures.append(pool.submit(imageio.imsave, str(out_path), im=img))
                            image_count += 1
                        if counter == fps:
                            counter = 0
                    for fut in futures:
                        fut.result()
            else:
                for _, img in tqdm(
                    enumerate(video_reader),
                    desc="\033[1;37m Capturing Frames... \033[00m",
                    unit="iter",
                    total=int(round(duration) * meta_data["fps"]),
                    disable=self.quiet,
                ):
                    counter += 1
                    if counter in selected_indices:
                        out_path = self.out_dir / self._format_filename(image_count)
                        imageio.imsave(str(out_path), im=img)
                        image_count += 1
                    if counter == fps:
                        counter = 0
        finally:
            video_reader.close()

        self.total_frames = image_count - 1
        self._log(
            f"\033[1;32;40m Done. Total frames captured: {self.total_frames} \033[00m"
        )
