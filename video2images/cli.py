"""Command-line interface for video2images."""

import argparse
import sys

from video2images.core import Video2Images


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Video to Image frame converter")
    parser._action_groups.pop()

    required = parser.add_argument_group("required arguments")
    optional = parser.add_argument_group("optional arguments")

    required.add_argument(
        "--video_filepath",
        type=str,
        help="The path to the video file",
        required=True,
    )
    optional.add_argument(
        "--start_time",
        type=int,
        help="Start time in seconds for the clip",
        default=None,
    )
    optional.add_argument(
        "--end_time",
        type=int,
        help="End time in seconds for the clip",
        default=None,
    )
    optional.add_argument(
        "--capture_rate",
        type=int,
        help="Number of frames to capture per second",
        default=None,
    )
    optional.add_argument(
        "--save_format",
        type=str,
        help="The output image format (e.g. .jpg, .png)",
        default=".jpg",
    )
    optional.add_argument(
        "--out_dir",
        type=str,
        help="Output directory for extracted clip and frames",
        default=None,
    )
    optional.add_argument(
        "--sampling_mode",
        type=str,
        choices=["first", "uniform"],
        help="Frame sampling strategy per second: 'first' or 'uniform'",
        default="first",
    )
    optional.add_argument(
        "--zero_pad",
        type=int,
        help="Zero-padding width for frame filenames (e.g. 6 -> 000001.jpg)",
        default=0,
    )
    optional.add_argument(
        "--quiet",
        action="store_true",
        help="Suppress progress bar and console output",
    )
    optional.add_argument(
        "--workers",
        type=int,
        help="Number of worker threads for parallel image saving (default: 1)",
        default=1,
    )
    return parser


def main(argv=None) -> None:
    args = build_parser().parse_args(argv)
    try:
        Video2Images(
            video_filepath=args.video_filepath,
            start_time=args.start_time,
            end_time=args.end_time,
            capture_rate=args.capture_rate,
            save_format=args.save_format,
            out_dir=args.out_dir,
            sampling_mode=args.sampling_mode,
            zero_pad=args.zero_pad,
            quiet=args.quiet,
            workers=args.workers,
        )
    except (ValueError, FileNotFoundError) as exc:
        sys.exit(f"\033[1;31m {exc} \033[00m")


if __name__ == "__main__":
    main()
