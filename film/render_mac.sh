#!/usr/bin/env bash
# Renders the film on a Mac with its GPU (Apple silicon, macOS 14 or later), then rebuilds the website frames.
#   ./render_mac.sh            1920x1080 + 1080x1920, 96 samples
#   ./render_mac.sh test       three stills, to look at before committing to the full render
#   ./render_mac.sh 4k         3840x2160 + 1440x2560, 128 samples (a long job; the website is still encoded from it at 1920 wide)
# Stop it at any time with Ctrl+C. Run the same command again and it carries on from the frames already done.
set -e; cd "$(dirname "$0")"
command -v ffmpeg >/dev/null || { echo "Install FFmpeg first:  brew install ffmpeg"; exit 1; }
command -v python3.13 >/dev/null || { echo "Install Python 3.13 first:  brew install python@3.13"; exit 1; }
[ -d venv ] || { python3.13 -m venv venv; venv/bin/pip install -q bpy==5.3.1 numpy scipy opencv-python-headless; }
export PATH="$PWD/venv/bin:$PATH" OPENCV_IO_ENABLE_OPENEXR=1
[ -f tex/granule_color.jpg ] || python3 textures.py
case "${1:-full}" in
 test) python3 film.py --at 0,.5,1 --w 1920 --h 1080 --samples 64; open frames; exit;;
 4k) OUT=frames_4k; W=3840 H=2160 PW=1440 PH=2560 S=128;;
 *) OUT=frames_mac; W=1920 H=1080 PW=1080 PH=1920 S=96;;
esac
caffeinate -i python3 film.py --frames 192 --w $W --h $H --samples $S --out $PWD/$OUT
caffeinate -i python3 film.py --frames 120 --w $PW --h $PH --samples $S --portrait --out $PWD/$OUT
FRAMES=$PWD/$OUT ./encode.sh
echo "Done. Now:  cd ../web && npm run build"
