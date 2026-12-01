#!/usr/bin/env python3
"""Dependency-free synthetic Rapid-index test of the December RC seeder."""
from pathlib import Path
import gzip
import hashlib
import importlib.util
import struct
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("fruit_seed", ROOT / "scripts/seed-fruit-december.py")
seedmod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(seedmod)


def fixture(data: Path, *, corrupt=False):
    records = []
    inputs = {
        "luarules/gadgets/gfx_overdrive_cables.lua": b"arm64CableFallback",
        "luarules/gadgets/shaders/gfx_overdrive_cables_fallback.vert.glsl": b"void main",
        "luarules/gadgets/shaders/gfx_overdrive_cables_fallback.frag.glsl": b"void main",
        "luaui/widgets/gui_chili_share.lua": b"[FRUIT Avatar v3]",
        "modinfo.lua": b"Zero-K v1.14.10.3",
    }
    inputs.update({f"assets/fixture_{i:04d}.txt": f"fixture {i}".encode()
                   for i in range(1001)})
    for name, contents in inputs.items():
        digest = hashlib.md5(contents).digest()
        h = digest.hex()
        pool = data / "pool" / h[:2] / (h[2:] + ".gz")
        pool.parent.mkdir(parents=True, exist_ok=True)
        with gzip.open(pool, "wb") as fh:
            fh.write(contents if not (corrupt and name == "modinfo.lua") else b"bad")
        namebytes = name.encode()
        records.append(bytes([len(namebytes)]) + namebytes + digest
                       + struct.pack(">II", 0, len(contents)))
    index = data / "packages" / seedmod.PACKAGE
    index.parent.mkdir(parents=True, exist_ok=True)
    with gzip.open(index, "wb") as fh:
        fh.write(b"".join(records))
    return index


class TestRapidSeeder(unittest.TestCase):
    def test_seed_valid_archive(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            data, resources = root / "data", root / "resources"
            fixture(data)
            manifest = seedmod.seed(data, resources)
            self.assertEqual(manifest["indexed_files"], 1006)
            self.assertTrue((resources / "defaults/packages" / seedmod.PACKAGE).is_file())
            self.assertFalse((resources / "defaults/chobby_config.json").exists())
            self.assertEqual(manifest["index_sha256"], hashlib.sha256(
                (data / "packages" / seedmod.PACKAGE).read_bytes()).hexdigest())

    def test_reject_corrupt_object(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            fixture(root / "data", corrupt=True)
            with self.assertRaisesRegex(ValueError, "Corrupt Rapid object"):
                seedmod.seed(root / "data", root / "resources")


if __name__ == "__main__":
    unittest.main()
