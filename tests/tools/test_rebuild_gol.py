"""Exercise asset edits through the same command used to build the playable Gol."""
import json
from pathlib import Path
import shutil
import struct
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[2]


def read_glb(path):
    data = path.read_bytes()
    magic, version, size, json_size, json_type = struct.unpack_from("<4sIII4s", data)
    assert (magic, version, size, json_type) == (b"glTF", 2, len(data), b"JSON")
    end_json = 20 + json_size
    bin_size, bin_type = struct.unpack_from("<I4s", data, end_json)
    assert end_json % 4 == 0 and bin_size % 4 == 0 and bin_type == b"BIN\0"
    assert end_json + 8 + bin_size == len(data)
    return json.loads(data[20:end_json]), data[end_json + 8:]


class GolSourceTest(unittest.TestCase):
    def test_authored_edits_and_failed_rebuild(self):
        with tempfile.TemporaryDirectory(prefix="wave gol-") as temp:
            directory = Path(temp) / "source"
            shutil.copytree(ROOT / "assets/gol/source", directory)
            source = directory / "gol.gltf"
            output = Path(temp) / "gol.glb"
            command = [sys.executable, ROOT / "tools/assets/rebuild_gol.py",
                       "--source", source, "--output", output]
            doc = json.loads(source.read_text(encoding="utf-8"))
            paint = next(m for m in doc["materials"] if m["name"] == "Hatch1000_paint")
            paint["pbrMetallicRoughness"]["baseColorFactor"] = [.15, .3, .9, 1]
            eye = next(n for n in doc["nodes"] if n["name"] == "DriverEye")
            eye["translation"][1] += .05
            image = next(i for i in doc["images"] if i["name"] == "Hatch1000_paint_albedo")
            other = next(i for i in doc["images"] if i["uri"] != image["uri"])
            shutil.copyfile(directory / other["uri"], directory / image["uri"])
            source.write_text(json.dumps(doc), encoding="utf-8")
            subprocess.run(command, check=True)
            packed, binary = read_glb(output)
            self.assertEqual(packed["asset"], {**doc["asset"], "generator": "Wave Native glTF packer 1.0"})
            for key in ("nodes", "materials", "meshes", "accessors", "extensionsUsed", "textures"):
                self.assertEqual(packed[key], doc[key])
            geometry = (directory / doc["buffers"][0]["uri"]).read_bytes()
            self.assertEqual(binary[:len(geometry)], geometry)
            self.assertEqual(packed["bufferViews"][:len(doc["bufferViews"])], doc["bufferViews"])
            for src, dst in zip(doc["images"], packed["images"], strict=True):
                self.assertNotIn("uri", dst)
                view = packed["bufferViews"][dst["bufferView"]]
                offset = view["byteOffset"]
                self.assertEqual(offset % 4, 0)
                actual = binary[offset:offset + view["byteLength"]]
                self.assertEqual(actual, (directory / src["uri"]).read_bytes(), src["uri"])
            self.assertNotIn("uri", packed["buffers"][0])
            good = output.read_bytes()
            subprocess.run(command, check=True)
            self.assertEqual(output.read_bytes(), good)

            for uri in ("textures/absent.png", "../outside.png"):
                with self.subTest(uri=uri):
                    image["uri"] = uri
                    source.write_text(json.dumps(doc), encoding="utf-8")
                    failed = subprocess.run(command, capture_output=True, text=True)
                    self.assertNotEqual(failed.returncode, 0)
                    self.assertIn(uri.split("/")[-1], failed.stderr)
                    self.assertEqual(output.read_bytes(), good)


if __name__ == "__main__":
    unittest.main()
