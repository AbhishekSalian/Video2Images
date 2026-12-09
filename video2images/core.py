"""Convert video files to image frames with optional clipping and capture rate."""

from datetime import datetime as dt
import sys
from pathlib import Path

import imageio
import moviepy.editor
from moviepy.video.io.ffmpeg_tools import ffmpeg_extract_subclip
from tqdm import tqdm

from video2images.constants import IMAGE_EXTENSIONS, VIDEO_EXTENSIONS


def _exit_error(message: str) -> None:
    sys.exit(f"\033[1;31m {message} \033[00m")


def _timestamp_folder_name() -> str:
    return "frames_folder_" + dt.now().strftime("%Y-%m-%d_%H-%M-%S")


class Video2Images:

    def __init__(
        self,
        video_filepath,
        start_time=None,
        end_time=None,
        capture_rate=None,
        save_format=".jpg",
        out_dir=None,
    ):
        """
        Args:
            video_filepath (str): Source path of the video.
            start_time (int, optional): Start time in seconds. Default 0.
            end_time (int, optional): End time in seconds. Default full duration.
            capture_rate (int, optional): Frames to capture per second. Default native FPS.
            save_format (str, optional): Output image extension. Default ``.jpg``.
            out_dir (str, optional): Output directory. Default subdirectory in CWD.
        """
        self.video_filepath = Path(video_filepath)
        self.start_time = start_time
        self.end_time = end_time
        self.capture_rate = capture_rate
        self.save_format = save_format if save_format.startswith(".") else f".{save_format}"
        self.out_dir = self._resolve_output_dir(out_dir)

        if capture_rate is not None and capture_rate <= 0:
            _exit_error("Capture Frame Capture Rate cannot be <= 0")

        if not self.video_filepath.is_file():
            _exit_error("Input video file does not exist or is not a file")

        file_extension = self._video_extension(self.video_filepath)
        if file_extension not in VIDEO_EXTENSIONS:
            _exit_error("Input a Valid Video File")

        if self.save_format.lower() not in IMAGE_EXTENSIONS:
            _exit_error("Input a valid image format")

        video_duration, vformat = self._get_duration()
        print(
            " Video Duration is "
            + f"\033[1;33m{vformat[0]}hr: {vformat[1]}min: {vformat[2]}sec \033[00m"
        )

        if self.end_time is not None and self.end_time > video_duration:
            _exit_error("End time is greater than total duration of video")

        if self.start_time is not None or self.end_time is not None:
            if self.start_time is None:
                self.start_time = 0
            elif self.end_time is None:
                self.end_time = video_duration

            cut_name = (
                f"{self.video_filepath.stem}_cut{self.video_filepath.suffix}"
            )
            cut_path = self.out_dir / cut_name
            ffmpeg_extract_subclip(
                str(self.video_filepath),
                self.start_time,
                self.end_time,
                targetname=str(cut_path),
            )
            self.video_filepath = cut_path

        self._extract_frames()

    def _resolve_output_dir(self, out_dir):
        folder_name = _timestamp_folder_name()
        if out_dir is None:
            target = Path.cwd() / folder_name
            target.mkdir(parents=True, exist_ok=False)
            print(f"\033[1;36m -> Making directory in {target} \033[00m")
            return target

        base = Path(out_dir)
        if not base.is_dir():
            _exit_error("Output directory does not exist! Please check the output path")

        target = base / folder_name
        target.mkdir(parents=True, exist_ok=False)
        return target

    @staticmethod
    def _video_extension(path: Path) -> str:
        ext = path.suffix.lstrip(".").lower()
        return ext

    def _get_duration(self):
        video = moviepy.editor.VideoFileClip(str(self.video_filepath))
        try:
            video_duration = int(video.duration)
        finally:
            video.close()

        seconds = video_duration
        hours = seconds // 3600
        seconds %= 3600
        mins = seconds // 60
        seconds %= 60
        return video_duration, [hours, mins, seconds]

    def _extract_frames(self):
        video_reader = imageio.get_reader(str(self.video_filepath))
        meta_data = video_reader.get_meta_data()
        fps = int(meta_data["fps"])

        print(" The input Video FPS is", fps, "frames/sec")

        if self.capture_rate is None:
            print(f" Capture rate is default FPS of input video i.e {fps} frames/sec")
            capture_rate = fps
        else:
            print(" Capture rate is", self.capture_rate, "frames/sec")
            capture_rate = self.capture_rate
            if capture_rate > fps:
                video_reader.close()
                _exit_error(
                    "Capture rate cannot be greater than maximum FPS of input video"
                )

        duration = meta_data["duration"]
        image_count = 1
        counter = 0
        cycle = capture_rate

        try:
            for _, img in tqdm(
                enumerate(video_reader),
                desc="\033[1;37m Capturing Frames... \033[00m",
                unit="iter",
                total=int(round(duration) * meta_data["fps"]),
            ):
                counter += 1
                if counter <= cycle:
                    out_path = self.out_dir / f"{image_count}{self.save_format}"
                    imageio.imsave(str(out_path), im=img)
                    image_count += 1
                if counter == fps:
                    counter = 0
        finally:
            video_reader.close()

        print(
            f"\033[1;32;40m Done. Total frames captured: {image_count - 1} \033[00m"
        )