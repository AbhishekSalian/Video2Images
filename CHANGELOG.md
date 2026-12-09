# Changelog

All notable changes to **Video2Images** are documented in this file.

## [1.6.1] - 2026-12-09
### Added
- **Multi-threaded frame saving (`workers`)**: Optional `workers` parameter and `--workers` CLI flag using `ThreadPoolExecutor` — achieves up to **1,615 frames/s** at 480p, **932 frames/s** at 720p, **455 frames/s** at 1080p, and **121 frames/s** at 4K (`workers=4`).
- **Reproducible scale benchmarks (`benchmarks/benchmark.py`)**: Benchmarks across 480p, 720p, 1080p, and 4K published to `README.md` and the documentation site.

### Changed
- **Dropped `moviepy` dependency**: Duration is now read directly via `imageio` and subclipping uses the bundled FFmpeg binary (`imageio-ffmpeg`) with lossless stream copy (`-c copy`). Total direct dependencies reduced to just 3 (`imageio`, `imageio-ffmpeg`, `tqdm`).
- Fixed incomplete `1.6` packaging by including the `moviepy`-free `core.py`, `cli.py`, `requirements.txt`, and updated test suite.

## [1.5] - 2026-12-09
### Added
- **Uniform frame sampling (`sampling_mode="uniform"`)**: Evenly distributes `capture_rate` frames across each second (default `"first"` preserves backward compatibility).
- **Zero-padded filenames (`zero_pad`)**: Optional zero-padding width (e.g. `zero_pad=6` → `000001.jpg`) for natural file sorting.
- **Quiet mode (`quiet=True`)**: Suppresses console prints and progress bar for notebooks and automated pipelines.
- **Instance metadata**: Exposes `total_frames`, `fps`, `duration`, and `out_dir` on `Video2Images` instances.
- **GitHub Pages documentation site & Interactive Playground**: Live docs with an in-browser frame extractor, ZIP download, and live Python/CLI code generator at `https://abhisheksalian.github.io/Video2Images/`.
- **`.zenodo.json`**: Explicit Zenodo creator and software metadata for future releases.

### Changed
- **Input validation before folder creation**: Prevents leaving empty `frames_folder_*` directories behind on invalid input.
- **Proper Python exceptions**: `Video2Images` raises `ValueError` and `FileNotFoundError` instead of calling `sys.exit()`; `cli.py` catches them and exits cleanly.

## [1.4] - 2026-12-09
### Added
- **Cross-platform support (Windows, macOS, Linux)**: Replaced manual `os.path.sep` joins with `pathlib.Path`, added case-insensitive extension checks, underscore-formatted timestamp folders, and proper reader/clip cleanup.
- **Standardized package layout**: Split into `video2images/core.py`, `video2images/cli.py`, `video2images/constants.py`, `video2images/__main__.py` (`python -m video2images`), and a `console_scripts` entry point.
- **Unit & integration test suite (`tests/`)**: Automated tests covering CLI parsing, validation, subclipping, and end-to-end MP4 frame extraction.
- **CI/CD pipelines**: GitHub Actions CI matrix across Ubuntu, macOS, and Windows (Python 3.10–3.12) plus automated PyPI Trusted Publishing.

## [1.3] - 2021-05-02
### Changed
- Package metadata, README documentation, and PyPI release updates.

## [1.2] - 2021-05-02
### Changed
- Renamed CLI argument `--filepath` to `--video_filepath`.
- Fixed Windows timestamp separator (`:` → `-`) and default output path handling.

## [1.1] - 2020-12-22
### Added
- Command-line sample usage and Zenodo DOI citation.
- Fixed `filepath` argument type (`int` → `str`).

## [1.0] - 2020-12-22
### Added
- Initial release of `Video2Images` with configurable `start_time`, `end_time`, `capture_rate`, `save_format`, and `out_dir`.
