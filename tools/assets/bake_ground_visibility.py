"""Bake diffuse sky visibility on the flat yard beneath the Gol in its rest pose."""
import argparse
from pathlib import Path

import numpy as np
import trimesh
from embreex.mesh_construction import TriangleMesh
from embreex.rtcore_scene import EmbreeScene
from PIL import Image, ImageFilter


def bake(source: Path, target: Path):
    model = trimesh.load_scene(source, process=False)
    scene = EmbreeScene()
    meshes = []
    for node in sorted(model.graph.nodes_geometry):
        transform, name = model.graph[node]
        mesh = model.geometry[name]
        material = mesh.visual.material
        if material.alphaMode in ("BLEND", "MASK"):
            continue
        points = trimesh.transform_points(mesh.vertices, transform)
        meshes.append(TriangleMesh(scene, points.astype("f4"), mesh.faces.astype("i4")))

    # Actor-local XZ in metres. One pixel is 31.25 mm on the ground.
    width, height = 192, 256
    x = ((np.arange(width) + 0.5) / width - 0.5) * 6
    z = ((np.arange(height) + 0.5) / height - 0.5) * 8
    xx, zz = np.meshgrid(x, z)
    origins = np.column_stack((xx.ravel(), np.full(xx.size, 0.001), zz.ravel())).astype("f4")
    hits = np.zeros(len(origins), dtype=np.uint16)
    directions = np.empty_like(origins)
    phase = np.random.default_rng(20261204).uniform(0, 2 * np.pi, len(origins))
    samples = 384
    for i in range(samples):
        r = np.sqrt((i + 0.5) / samples)
        angle = i * np.pi * (3 - np.sqrt(5)) + phase
        directions[:, 0] = r * np.cos(angle)
        directions[:, 1] = np.sqrt(1 - r * r)
        directions[:, 2] = r * np.sin(angle)
        hits += scene.run(origins, directions, query="OCCLUDED") >= 0
    # Smoothly end the finite projection, so clamped sampling away from the
    # car always sees an open sky. Only indirect illumination uses this map.
    edge = np.minimum(3 - np.abs(xx), 4 - np.abs(zz))
    weight = np.clip((edge - 0.04) / 0.45, 0, 1)
    t = weight * weight * (3 - 2 * weight)
    visibility = 1 - t * hits.reshape(height, width) / samples
    image = Image.fromarray(np.rint(255 * visibility).astype("uint8"))
    image.filter(ImageFilter.GaussianBlur(0.6)).save(target)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    bake(args.model, args.output)
