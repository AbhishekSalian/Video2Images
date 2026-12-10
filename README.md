[![PyPI version](https://img.shields.io/pypi/v/video2images?label=PyPI&logo=pypi&logoColor=white&color=3775A9)](https://pypi.org/project/video2images/)
[![Python](https://img.shields.io/badge/python-3.7%2B-3776AB?logo=python&logoColor=white)](https://pypi.org/project/video2images/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![CI](https://github.com/AbhishekSalian/Video2Images/actions/workflows/ci.yml/badge.svg)](https://github.com/AbhishekSalian/Video2Images/actions/workflows/ci.yml)
[![Docs](https://img.shields.io/badge/docs-GitHub%20Pages-blue)](https://abhisheksalian.github.io/Video2Images/)
![Open Source? Yes!](https://badgen.net/badge/Open%20Source%20%3F/Yes%21/blue?icon=github)
[![made-with-python](https://img.shields.io/badge/Made%20with-Python-1f425f.svg)](https://www.python.org/)
[![install](https://img.shields.io/badge/pip%20install-video2images-green)](https://pypi.org/project/video2images/)

[![DOI](https://img.shields.io/badge/DOI-10.5281%2Fzenodo.4384147-blue)](https://zenodo.org/badge/latestdoi/299598465)
[![Downloads](https://pepy.tech/badge/video2images)](https://pepy.tech/project/video2images)
[![Downloads](https://pepy.tech/badge/video2images/month)](https://pepy.tech/project/video2images)
[![Downloads](https://pepy.tech/badge/video2images/week)](https://pepy.tech/project/video2images)

<p align="center">
<img src="https://raw.githubusercontent.com/AbhishekSalian/Video2Images/master/image/logo.png"></a>
</p>


## About
A fast, lightweight, cross-platform Python library and CLI to convert video data into image frames for computer vision, ML datasets, and video annotation.

📖 **Full Documentation & Interactive Playground:** [https://abhisheksalian.github.io/Video2Images/](https://abhisheksalian.github.io/Video2Images/)

### Key Features
- **Ultra-Lightweight (No `moviepy`)** — Only 3 direct dependencies (`imageio`, `imageio-ffmpeg`, `tqdm`); installs in seconds.
- **High-Throughput & Parallel** — Up to **1,615 frames/s** at 480p, **455 frames/s** at 1080p, and **121 frames/s** at 4K with `workers=4`.
- **Flexible Sampling** — Capture all frames, first *N* frames/sec, or evenly spaced frames (`sampling_mode="uniform"`).
- **Lossless Subclipping** — Extract exact `start_time` / `end_time` intervals directly via bundled FFmpeg.
- **ML-Ready Output** — Optional zero-padded filenames (`zero_pad=6` → `000001.jpg`), `quiet=True` mode, and clean Python exceptions.
- **Cross-Platform** — Tested in CI on **Windows, macOS, and Linux** across Python 3.10–3.12.

The main reason why I created this library is to ease the video to image frames conversion process. During video annotation we need frames of an video or a subpart of a video and that too custom frame capture rate, so this problems led to this library development.

## How to install?

From PyPI:

```bash
pip install video2images
```

From a local clone (Windows, macOS, or Linux):

```bash
pip install -e .
```

## Requirements
It will be automatically installed (lightweight — no `moviepy` required!)
- `tqdm`, `imageio`, `imageio-ffmpeg`

## Class Object Argument Description
<table>
<thead>
  <tr>
    <th>Argument</th>
    <th>Description</th>
  </tr>
</thead>
<tbody>
  <tr>
    <td>video_filepath</td>
    <td>source path of the video</td>
  </tr>
  <tr>
    <td>start_time</td>
    <td>Default is None i.e 0s will be considered</td>
  </tr>
  <tr>
    <td>end_time</td>
    <td>Default is None i.e  till last duration will be <br>considered</td>
  </tr>
  <tr>
    <td>capture_rate</td>
    <td>No. of frames you want to capture per second.<br>For e.g if my capture_rate= 20 then only first 20<br>frames will captured out of input Frames per second rate</td>
  </tr>
  <tr>
    <td>save_format</td>
    <td>Output frame image extension. By default ".jpg"</td>
  </tr>
  <tr>
    <td>out_dir</td>
    <td>Output directory for saving images. If not specified <br>a folder will be made in current directory and saved</td>
  </tr>
  <tr>
    <td>sampling_mode</td>
    <td>Frame sampling per second: <code>"first"</code> (default) or <code>"uniform"</code> (evenly spaced)</td>
  </tr>
  <tr>
    <td>zero_pad</td>
    <td>Zero-padding width for frame filenames (e.g. <code>6</code> → <code>000001.jpg</code>). Default <code>0</code></td>
  </tr>
  <tr>
    <td>quiet</td>
    <td>Suppress progress bar and console output when <code>True</code>. Default <code>False</code></td>
  </tr>
  <tr>
    <td>workers</td>
    <td>Worker threads for parallel image saving (e.g. <code>workers=4</code> gives ~3× faster 1080p PNG export). Default <code>1</code></td>
  </tr>
</tbody>
</table>
</br>

#### **Note**:- The capture_rate if not specified will consider the original video frames per second rate

## Frame Capture Rate Explaination
<p align="center">
<img src="https://raw.githubusercontent.com/AbhishekSalian/Video2Images/master/image/capture%20rate.png"></a>
</p>

## Valid Extensions

### For Video
- .mov
- .avi
- .mpg
- .mpeg
- .mp4
- .mkv
- .wmv

### For Image
- .jpg, .jpeg
- .png
- .bmp
- .tiff, .tif
- .dicom, .dcm

## How to use?

### Minimal setting (Basic)
```
from video2images import Video2Images


Video2Images(video_filepath="--path-to-video-file--",
             out_dir="--path-to-output-directory--")

```

### Want to capture frames in between some interval
```
from video2images import Video2Images


# Lets take start_time to be 2mins i.e 120s
# & end_time to be 10 mins i,e 600s out of 20mins videos

Video2Images(video_filepath="--path-to-video-file--",
             start_time=120,
             end_time=600,
             out_dir="--path-to-output-directory--")

```
### Want only first 'f' frames out of 30 frames per second
```
from video2images import Video2Images


# Let say f = 20 i.e capturing only first 20 frames
Video2Images(video_filepath="--path-to-video-file--",
             capture_rate=20,
             out_dir="--path-to-output-directory--")
```

### Want output image to be saved in png or other format
```
from video2images import Video2Images


Video2Images(video_filepath="--path-to-video-file--",
             save_format=".png",
             out_dir="--path-to-output-directory--")

```
## From command line

After installation, use the `video2images` command on any platform. Paths may be absolute or relative; use forward slashes or your OS-native separators.

**Linux / macOS:**

```bash
video2images --video_filepath /path/to/video.mp4 \
  --start_time 120 \
  --end_time 600 \
  --capture_rate 20 \
  --save_format .jpg \
  --out_dir /path/to/output
```

**Windows (Command Prompt or PowerShell):**

```bat
video2images --video_filepath C:\Videos\input.mp4 --out_dir C:\Videos\output
```

You can also run without installing a console script:

```bash
python -m video2images --video_filepath /path/to/video.mp4 --out_dir /path/to/output
```

#### **Note**:- The output will be saved in a subfolder named `frames_folder_{timestamp}` under the chosen (or current) directory.

## Project layout

```
video2images/          # Python package
  core.py              # Video2Images class
  cli.py               # Command-line entry
  constants.py         # Supported file extensions
  __main__.py          # python -m video2images
requirements.txt       # Dependency list for local dev
pyproject.toml         # PEP 517 build config
setup.py               # Package metadata and console_scripts
```


## Output Process Screenshot


<p align="left">
<img src="https://raw.githubusercontent.com/AbhishekSalian/Video2Images/master/image/output_ss.png"></a>
</p>

## Benchmarks

Measured with `benchmarks/benchmark.py` (`video2images==1.6.1`, Apple Silicon arm64, Python 3.14, 30 FPS MP4 videos):

| Resolution | Duration | Mode | Format | Frames Saved | Time (s) | Throughput |
|---|---:|---|---|---:|---:|---:|
| 480p (854×480) | 10s | All frames (30 fps) | `.jpg` | 300 | 0.41s | **723.1 frames/s** |
| 480p (854×480) | 10s | All frames (30 fps, 4 workers) | `.jpg` | 300 | 0.19s | **1,615.8 frames/s** |
| 480p (854×480) | 10s | 5 fps uniform | `.jpg` | 50 | 0.18s | **276.5 frames/s** |
| 480p (854×480) | 10s | 5 fps uniform (4 workers) | `.png` | 50 | 0.15s | **325.9 frames/s** |
| 720p (1280×720) | 10s | All frames (30 fps) | `.jpg` | 300 | 0.69s | **435.2 frames/s** |
| 720p (1280×720) | 10s | All frames (30 fps, 4 workers) | `.jpg` | 300 | 0.32s | **932.9 frames/s** |
| 720p (1280×720) | 10s | 5 fps uniform | `.jpg` | 50 | 0.33s | **151.6 frames/s** |
| 720p (1280×720) | 10s | 5 fps uniform (4 workers) | `.png` | 50 | 0.27s | **187.4 frames/s** |
| 1080p (1920×1080) | 10s | All frames (30 fps) | `.jpg` | 300 | 1.56s | **192.7 frames/s** |
| 1080p (1920×1080) | 10s | All frames (30 fps, 4 workers) | `.jpg` | 300 | 0.66s | **455.4 frames/s** |
| 1080p (1920×1080) | 10s | 5 fps uniform | `.jpg` | 50 | 0.68s | **73.2 frames/s** |
| 1080p (1920×1080) | 10s | 5 fps uniform (4 workers) | `.png` | 50 | 0.56s | **88.6 frames/s** |
| 4K (3840×2160) | 5s | All frames (30 fps) | `.jpg` | 150 | 2.95s | **50.8 frames/s** |
| 4K (3840×2160) | 5s | All frames (30 fps, 4 workers) | `.jpg` | 150 | 1.24s | **121.2 frames/s** |
| 4K (3840×2160) | 5s | 5 fps uniform | `.jpg` | 25 | 1.38s | **18.1 frames/s** |
| 4K (3840×2160) | 5s | 5 fps uniform (4 workers) | `.png` | 25 | 1.08s | **23.2 frames/s** |

Reproduce on your own machine:

```bash
python benchmarks/benchmark.py
```

## Author

I will be happy to connect with you guys!!

[Linkedin](https://www.linkedin.com/in/abhishek-c-salian/)

[Twitter](https://www.twitter.com/@ACSalian)


## Citation
```
@software{abhishek_c_salian_2026_25009812,
  author       = {Abhishek C. Salian},
  title        = {Video2Images: A python library for video frames extraction for video annotation based task},
  month        = dec,
  year         = 2026,
  publisher    = {Zenodo},
  version      = {v1.6.1},
  doi          = {10.5281/zenodo.25009812},
  url          = {https://doi.org/10.5281/zenodo.25009812}
}
```

### **Any suggestions are most welcome.**
