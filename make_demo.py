#!/usr/bin/env python3
"""Prepares the demo song for the website.

  python3 make_demo.py ../WaveSynth/clips/voyage/mix.wav

The mix comes from tools/demo/make_voyage.py in the synth's repository. Writes
docs/audio/ebb-and-orbit.mp3 and docs/audio/ebb-and-orbit.bin, which the player
(docs/demo.js) draws: 200 bytes for the bars of the whole song, then 12 times
a second 40 bytes, the strength of the sound from low to high. Needs numpy,
scipy and ffmpeg.
"""
import pathlib
import subprocess
import sys

import numpy as np
from scipy import ndimage, signal
from scipy.io import wavfile

BARS, BANDS, FPS = 200, 40, 12  # as in docs/demo.js
OUT = pathlib.Path(__file__).parent / "docs" / "audio"

if len(sys.argv) != 2:
    sys.exit(__doc__)
OUT.mkdir(exist_ok=True)
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", sys.argv[1], "-map_metadata", "-1", "-codec:a", "libmp3lame", "-b:a", "192k",
                "-metadata", "title=Ebb and Orbit", "-metadata", "artist=Karkinos K8", str(OUT / "ebb-and-orbit.mp3")], check=True)

rate, x = wavfile.read(sys.argv[1])
x = x.astype(np.float64).mean(axis=1)
loud = np.array([np.sqrt((part ** 2).mean()) for part in np.array_split(x, BARS)])
bars = (loud / loud.max()) ** 0.8

size = 8192
frames = int(np.ceil(len(x) / rate * FPS))
padded = np.pad(x, (size // 2, size))
window = signal.windows.hann(size)
freq = np.fft.rfftfreq(size, 1 / rate)
edges = np.geomspace(45, 11000, BANDS + 1)
centre, width = np.sqrt(edges[1:] * edges[:-1]), np.diff(edges)
# each band a soft bell, at least two bins wide, so that the low ones have something in them
bells = np.exp(-0.5 * ((freq[None] - centre[:, None]) / np.maximum(width, 2 * freq[1])[:, None] * 1.6) ** 2)
bells /= bells.sum(axis=1, keepdims=True)
level = np.empty((frames, BANDS))
for i in range(frames):
    at = int(i / FPS * rate)
    level[i] = 10 * np.log10(bells @ np.abs(np.fft.rfft(padded[at: at + size] * window)) ** 2 + 1e-9)
# every band between its own floor and top, so that the highs move as much as the lows
top = np.percentile(level, 99.5, axis=0)
shape = np.clip((level - top + 34) / 34, 0, 1) ** 1.7
# a held chord would be a standing wall: what is new stands out
rest = ndimage.uniform_filter1d(shape, int(1.5 * FPS), axis=0)
shape = np.clip(0.75 * shape + 0.9 * (shape - rest), 0, 1)
data = np.concatenate([bars, shape.ravel()])
(OUT / "ebb-and-orbit.bin").write_bytes(np.round(data * 255).astype(np.uint8).tobytes())
print(f"{len(x) / rate:.1f} s, {frames} frames; mean {shape.mean():.2f}, 95 % below {np.percentile(shape, 95):.2f}")
