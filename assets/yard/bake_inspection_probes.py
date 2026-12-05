"""Bake local specular light for the Gol from the meshes of the inspection bay."""
import argparse
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

import cv2
import numpy as np
from embreex.mesh_construction import TriangleMesh
from embreex.rtcore_scene import EmbreeScene

from prepare_probe import PARK_YAW, ROOT, fill_solar_disc, read_image, sample_surface

sys.path.insert(0, str(ROOT.parents[1] / "src/render"))
from inspection_canopy import CANOPY_FINISHES, canopy_triangles


def directions(width, height):
    latitude = np.pi * (.5 - (np.arange(height)[:, None] + .5) / height)
    angle = PARK_YAW - 2 * np.pi * ((np.arange(width)[None, :] + .5) / width - .5)
    x = np.cos(latitude) * np.sin(angle)
    y = np.broadcast_to(np.sin(latitude), x.shape)
    z = np.cos(latitude) * np.cos(angle)
    return np.stack((x, y, z), axis=-1).reshape(-1, 3).astype('f4')


class Shelter:
    def __init__(self):
        faces = list(canopy_triangles())
        points = np.array([f[1:] for f in faces], dtype='f4')
        self.opal = np.array([f[0] == "canopy_skylight" for f in faces])
        self.albedo = np.array([CANOPY_FINISHES[f[0]][0][::-1] for f in faces], dtype='f4')
        normal = np.cross(points[:, 1] - points[:, 0], points[:, 2] - points[:, 0])
        self.normals = normal / np.linalg.norm(normal, axis=1, keepdims=True)
        self.scene = EmbreeScene()
        self.mesh = TriangleMesh(self.scene, points)

    def blocked(self, points, sun):
        return self.scene.run(points, np.broadcast_to(sun, points.shape).copy(),
                              query='OCCLUDED') >= 0


def bake(cmgen, output):
    width, height = 1024, 512
    environment = read_image('park_parking_indirect.hdr', cv2.IMREAD_UNCHANGED)
    sky = read_image('park_parking.hdr', cv2.IMREAD_UNCHANGED)
    sunlight = fill_solar_disc(sky) / np.pi
    sun = np.array([np.cos(PARK_YAW) * -.422 + np.sin(PARK_YAW) * .574, .706,
                    np.sin(PARK_YAW) * .422 + np.cos(PARK_YAW) * .574], dtype='f4')
    rays = directions(width, height)
    coarse = cv2.resize(environment, (64, 32), interpolation=cv2.INTER_AREA).reshape(-1, 3)
    samples = directions(64, 32)
    # Integrate the measured hemispherical sky and pavement bounce at the bay surfaces.
    radiance = coarse * (np.sqrt(np.maximum(0, 1 - samples[:, 1:2] ** 2)) * (2 * np.pi / len(coarse)))
    shelter = Shelter()
    normals, inverse = np.unique(shelter.normals.round(4), axis=0, return_inverse=True)
    fill = (np.maximum(0, normals @ samples.T) @ radiance)[inverse]
    direct = np.maximum(0, shelter.normals @ sun)[:, None] * sunlight
    floor_fill = np.maximum(0, samples[:, 1]) @ radiance
    daylight = cv2.resize(sky, (width, height), interpolation=cv2.INTER_AREA).reshape(-1, 3)
    wall_normals = np.array([(1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1)])
    wall_fill = np.maximum(0, wall_normals @ samples.T) @ radiance
    output.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output) as temp:
        stage = Path(temp)
        def cook(name, panorama):
            hdr = stage / (name + '.hdr')
            if not cv2.imwrite(str(hdr), panorama):
                raise OSError(hdr)
            subprocess.run([str(cmgen), '-q', '--size=128', '--ibl-samples=256', '--format=ktx',
                            '--deploy=' + str(stage / 'probe'), str(hdr)], check=True)
            shutil.copyfile(stage / 'probe/probe_ibl.ktx', stage / (name + '.ktx'))

        cook('open', environment)
        for z in (8, 17, 26):
            for x in (-18, 0, 18):
                origin = np.array([x, .90, z], dtype='f4')
                origins = np.broadcast_to(origin, rays.shape).copy()
                result = shelter.scene.run(origins, rays, output=1)
                ids, depth = result['primID'], result['tfar']
                floor_dist = np.where(rays[:, 1] < 0, -.9 / np.minimum(-1e-8, rays[:, 1]), np.inf)
                # The 1 m concrete perimeter occludes low surfaces outside the pad.
                dx, dz = rays[:, 0], rays[:, 2]
                wall_x = (22 - np.sign(dx) * x) / np.maximum(np.abs(dx), 1e-8)
                wall_z = (36 - np.sign(dz) * z) / np.maximum(np.abs(dz), 1e-8)
                wall_dist = np.minimum(wall_x, wall_z)
                wall_top = origin[1] + wall_dist * rays[:, 1]
                obstruction = np.where(wall_top < 1, wall_dist, np.inf)
                pix = daylight.copy()
                ground = floor_dist < wall_dist
                # Sample the real pavement and concrete at the local intersection, with
                # the same physical tile sizes and base-colour factors as the yard mesh.
                distance = np.minimum(floor_dist, wall_dist)
                surface = origin + rays * distance[:, None]
                px, pz = (surface[:, i].reshape(height, width) for i in (0, 2))
                asphalt = sample_surface('asphalt', px / 4.04, pz / 4.04)
                tone = .81 + .10 * np.sin(px * .35 + pz * .09) + .07 * np.cos(pz * .23 - px * .14)
                albedo = (asphalt * (.36 * tone[:, :, None])).reshape(-1, 3)
                lit = ~shelter.blocked(surface[ground] + .003 * sun, sun)
                pix[ground] = albedo[ground] * (floor_fill + lit[:, None] * sunlight * sun[1])

                wall = ~ground & (wall_top < 1)
                side = wall_x < wall_z
                u = np.where(side, surface[:, 2], surface[:, 0]).reshape(height, width)
                v = -wall_top.reshape(height, width)
                concrete = sample_surface('concrete', u / 1.59, v / 1.59).reshape(-1, 3)
                face = np.where(side, (dx > 0).astype(int), 2 + (dz > 0).astype(int))[wall]
                lit = ~shelter.blocked(surface[wall] + .003 * sun, sun)
                direct_wall = np.maximum(0, wall_normals[face] @ sun) * lit
                pix[wall] = (concrete[wall] * [.79, .81, .83]
                             * (wall_fill[face] + direct_wall[:, None] * sunlight))
                hit = (ids >= 0) & (depth < np.minimum(floor_dist, obstruction))
                idx = ids[hit]
                pts = origin + rays[hit] * depth[hit, None]
                lit = ~shelter.blocked(pts + .008 * sun, sun)
                pix[hit] = shelter.albedo[idx] * (fill[idx] + lit[:, None] * direct[idx])
                # The opal roof sheets scatter light from the exposed upper face.
                transmitted = .65 * (floor_fill + sunlight * sun[1])
                pix[np.flatnonzero(hit)[shelter.opal[idx]]] += transmitted
                cook(f'x{x}_z{z}', pix.reshape(height, width, 3))

        # Publish complete files only after all stations have baked successfully.
        for probe in stage.glob('*.ktx'):
            probe.replace(output / probe.name)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--cmgen', type=Path, required=True)
    parser.add_argument('--output', type=Path, default=ROOT / 'inspection_probes')
    args = parser.parse_args()
    bake(args.cmgen.resolve(), args.output)
