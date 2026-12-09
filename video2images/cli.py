"""Command-line interface for video2images."""

import argparse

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
    return parser


def main(argv=None) -> None:
    args = build_parser().parse_args(argv)
    Video2Images(
        video_filepath=args.video_filepath,
        start_time=args.start_time,
        end_time=args.end_time,
        capture_rate=args.capture_rate,
        save_format=args.save_format,
        out_dir=args.out_dir,
    )


if __name__ == "__main__":
    main()