"""Prepare the indirect-light probe from the original HDR (offline; NumPy/OpenCV)."""
from pathlib import Path

import cv2
import numpy as np

root = Path(__file__).resolve().parent
source = root / "park_parking.hdr"
panorama = cv2.imread(str(source), cv2.IMREAD_UNCHANGED)
if panorama is None or panorama.ndim != 3 or panorama.shape[2] != 3:
    raise ValueError(f"Panorama HDR RGB inválido: {source}")
height, width, _ = panorama.shape
# In the photographed sky, replace the 0.5-degree solar disc and its lens bloom
# with adjacent sky radiance. The game lights and shadows this disc separately.
bright_y, bright_x = np.where(panorama.max(axis=2) > 0.5 * panorama.max())
cx, cy = np.median(bright_x), np.median(bright_y)
dx = np.arange(width) - cx
dy = np.arange(height) - cy
lat = np.pi * (0.5 - cy / height)
degrees = np.hypot(dx[None, :] * np.cos(lat) * 360 / width, dy[:, None] * 180 / height)
weight = np.clip((2.4 - degrees) / 1.2, 0, 1)
patch = degrees < 2.4
sample = (degrees > 2.5) & (degrees < 3.5)
sky = np.median(panorama[sample], axis=0)
panorama[patch] += weight[patch, None] * (sky - panorama[patch])
filtered = cv2.resize(panorama, (1024, 512), interpolation=cv2.INTER_AREA)
if not cv2.imwrite(str(root / "park_parking_indirect.hdr"), filtered):
    raise RuntimeError("Falha ao gravar a sonda de luz indireta")
