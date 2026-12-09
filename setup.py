from setuptools import find_packages, setup

with open("README.md", encoding="utf-8") as f:
    long_description = f.read()

requirements = [
    "tqdm",
    "imageio",
    # moviepy 2.x removed `moviepy.editor`, which core.py imports.
    "moviepy<2",
    "imageio-ffmpeg>=0.4.2",
]

setup(
    name="video2images",
    version="1.4",
    description="Video 2 Image converter",
    long_description=long_description,
    long_description_content_type="text/markdown",
    author="Abhishek C. Salian",
    author_email="abhishek.c.salian@gmail.com",
    url="https://github.com/AbhishekSalian/Video2Images",
    license="MIT License",
    packages=find_packages(),
    include_package_data=True,
    install_requires=requirements,
    python_requires=">=3.7",
    entry_points={
        "console_scripts": [
            "video2images=video2images.cli:main",
        ],
    },
    classifiers=[
        "Programming Language :: Python :: 3",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Development Status :: 4 - Beta",
        "Intended Audience :: Science/Research",
        "Intended Audience :: Developers",
        "Topic :: Software Development :: Libraries :: Python Modules",
        "Natural Language :: English",
    ],
)