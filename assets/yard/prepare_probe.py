"""Bake the yard's static reflection and irradiance probe (offline, OpenCV/NumPy)."""
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parent
PI = np.pi
PARK_YAW = 2.08


def read_image(filename, mode):
    path = ROOT / filename
    image = cv2.imread(str(path), mode)
    if image is None or image.ndim != 3 or image.shape[2] != 3:
        raise ValueError(f"Imagem RGB inválida: {path}")
    return image


def fill_solar_disc(panorama):
    # The renderer accounts for the solar disc with a separate directional light.
    height, width = panorama.shape[:2]
    bright_y, bright_x = np.where(panorama.max(axis=2) > .5 * panorama.max())
    cx, cy = np.median(bright_x), np.median(bright_y)
    dx = (np.arange(width) - cx) * np.cos(PI * (.5 - cy / height)) * 360 / width
    dy = (np.arange(height) - cy) * 180 / height
    degrees = np.hypot(dx[None, :], dy[:, None])
    patch = degrees < 2.4
    sky = np.median(panorama[(degrees > 2.5) & (degrees < 3.5)], axis=0)
    weight = np.clip((2.4 - degrees[patch]) / 1.2, 0, 1)
    removed = weight[:, None] * (panorama[patch] - sky)
    # Integrate the incident sunlight before removing its disc from reflection.
    rows = np.nonzero(patch)[0]
    solid_angle = (2 * PI / width) * (PI / height) * np.cos(PI * (.5 - (rows + .5) / height))
    panorama[patch] -= removed
    return np.sum(removed * solid_angle[:, None], axis=0)


def sample_surface(name, u, v):
    # Only centimetre-scale and larger detail survives the subsequent cubemap filter.
    texture = read_image(name + "_color.jpg", cv2.IMREAD_COLOR).astype(np.float32) / 255
    texture = np.where(texture <= .04045, texture / 12.92, ((texture + .055) / 1.055) ** 2.4)
    texture = cv2.resize(texture, (64, 64), interpolation=cv2.INTER_AREA)
    return cv2.remap(texture, (u % 1 * 64).astype('float32'), (v % 1 * 64).astype('float32'),
                     cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)


def bake():
    sky = read_image("park_parking.hdr", cv2.IMREAD_UNCHANGED)
    sunlight = fill_solar_disc(sky)
    # Two samples per axis before reducing to the stored 1024 x 512 panorama.
    width, height = 2048, 1024
    sky = cv2.resize(sky, (width, height), interpolation=cv2.INTER_AREA)
    latitude = PI * (.5 - (np.arange(height)[:, None] + .5) / height)
    longitude = 2 * PI * ((np.arange(width)[None, :] + .5) / width - .5)
    # cmgen's default mirrored equirectangular mapping, rotated as in yard.cpp.
    x = np.cos(latitude) * np.sin(PARK_YAW - longitude)
    y = np.sin(latitude)
    z = np.cos(latitude) * np.cos(PARK_YAW - longitude)
    solid_angle = (2 * PI / width) * (PI / height) * np.cos(latitude)
    sun = np.array([-.422, .706, .574])
    sx = np.cos(PARK_YAW) * sun[0] + np.sin(PARK_YAW) * sun[2]
    sz = -np.sin(PARK_YAW) * sun[0] + np.cos(PARK_YAW) * sun[2]

    def illumination(nx, ny, nz):
        cosine = np.maximum(0, nx * x + ny * y + nz * z)
        weights = cosine * solid_angle * (y > 0) / PI
        sky_fill = np.einsum('ij,ijc->c', weights, sky)
        direct = max(0, nx * sx + ny * sun[1] + nz * sz) * sunlight / PI
        return sky_fill + direct

    # Raycast from bodywork height at the centre of the playable 44 x 72 m pad.
    eye_height = .90
    hit_x = 22 / np.maximum(np.abs(x), 1e-8)
    hit_z = 36 / np.maximum(np.abs(z), 1e-8)
    wall = np.minimum(hit_x, hit_z)
    wall_y = eye_height + y * wall
    ground = wall_y < 0
    distance = np.where(ground, eye_height / np.maximum(-y, 1e-8), wall)
    px, pz = distance * x, distance * z

    walls = {(nx, nz): illumination(nx, 0, nz)
             for nx, nz in [(1, 0), (-1, 0), (0, 1), (0, -1)]}
    asphalt = sample_surface("asphalt", px / 4.04, pz / 4.04)
    tone = .81 + .10 * np.sin(px * .35 + pz * .09) + .07 * np.cos(pz * .23 - px * .14)
    pavement = asphalt * (.36 * tone[:, :, None]) * illumination(0, 1, 0)
    sky[ground] = pavement[ground]

    # Each inside wall receives the measured sky, the yard sun and one diffuse
    # bounce from the pavement below it. Retain the photograph above the walls.
    side_wall = hit_x < hit_z
    wu = np.where(side_wall, pz, px) / 1.59
    concrete = sample_surface("concrete", wu, -wall_y / 1.59) * [.79, .81, .83]
    ground_bounce = .5 * pavement[ground].mean(axis=0)
    for (nx, nz), wall_light in walls.items():
        face = (side_wall & (nx * x < 0)) if nx else (~side_wall & (nz * z < 0))
        mask = face & (wall_y >= 0) & (wall_y < 1)
        sky[mask] = concrete[mask] * (wall_light + ground_bounce)

    result = cv2.resize(sky, (1024, 512), interpolation=cv2.INTER_AREA)
    if not cv2.imwrite(str(ROOT / "park_parking_indirect.hdr"), result):
        raise RuntimeError("Falha ao gravar a sonda de luz indireta")


if __name__ == "__main__":
    bake()
