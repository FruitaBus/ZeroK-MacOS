#!/usr/bin/env python3
"""Seed an *offline-only* first-install F.R.U.I.T. candidate from a patched Rapid cache.

Never copy settings, credentials, maps or extra packages from a developer profile.
This is not the production multiplayer-safe delivery mechanism.
"""
from __future__ import annotations
from pathlib import Path
import gzip
import hashlib
import json
import shutil
import struct

PACKAGE = "ea34cf7623f03a43a2ab5f263f00e849.sdp"
REQUIRED = {
    "luarules/gadgets/gfx_overdrive_cables.lua": b"arm64CableFallback",
    "luarules/gadgets/shaders/gfx_overdrive_cables_fallback.vert.glsl": b"void main",
    "luarules/gadgets/shaders/gfx_overdrive_cables_fallback.frag.glsl": b"void main",
    "luaui/widgets/gui_chili_share.lua": b"[FRUIT Avatar v3]",
    "modinfo.lua": b"Zero-K",
}


def scan_index(path: Path):
    with gzip.open(path, "rb") as stream:
        raw = stream.read()
    out = {}
    i = 0
    while i < len(raw):
        length = raw[i]
        i += 1
        if length == 0 or i + length + 24 > len(raw):
            raise ValueError("Invalid Rapid SDP record")
        name = raw[i:i + length].decode("utf-8")
        i += length
        digest = raw[i:i + 16]
        i += 16
        _crc, size = struct.unpack_from(">II", raw, i)
        i += 8
        p = Path(name)
        if p.is_absolute() or ".." in p.parts or "\\" in name:
            raise ValueError("Unsafe archive filename: " + name)
        name = name.casefold()
        if name in out:
            raise ValueError("Duplicate Rapid filename: " + name)
        out[name] = (digest, size)
    if len(out) < 1000:
        raise ValueError("Unexpectedly small game archive")
    for name in REQUIRED:
        if name not in out:
            raise ValueError("Missing December game file: " + name)
    return out


def seed(source: Path, resources: Path, *, check_all=True):
    """Copy exactly the game's Rapid objects into Resources/defaults.

    Caller must run this on an unmodified, staging-only .app before code signing.
    """
    source = Path(source)
    resources = Path(resources)
    original_index = source / "packages" / PACKAGE
    if not original_index.is_file():
        raise ValueError("December Rapid index not available: " + str(original_index))
    entries = scan_index(original_index)
    copies = {}
    for name, (digest, size) in entries.items():
        hexhash = digest.hex()
        pool_object = source / "pool" / hexhash[:2] / (hexhash[2:] + ".gz")
        if not pool_object.is_file():
            raise ValueError("Missing Rapid pool object: " + name)
        if check_all or name in REQUIRED:
            with gzip.open(pool_object, "rb") as fh:
                data = fh.read()
            if len(data) != size or hashlib.md5(data).digest() != digest:
                raise ValueError("Corrupt Rapid object: " + name)
            if name in REQUIRED and REQUIRED[name] not in data:
                raise ValueError("Missing F.R.U.I.T. patch marker in: " + name)
        copies[hexhash] = pool_object
    defaults = resources / "defaults"
    if (defaults / "packages" / PACKAGE).exists():
        raise ValueError("Refusing to overwrite existing bundled December package")
    if (defaults / "pool").exists():
        raise ValueError("Refusing to mix the December pool with existing bundled files")
    (defaults / "packages").mkdir(parents=True, exist_ok=True)
    shutil.copy2(original_index, defaults / "packages" / PACKAGE)
    for h, path in copies.items():
        dest = defaults / "pool" / h[:2] / (h[2:] + ".gz")
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, dest)
    manifest = {
        "purpose": "Offline-only candidate. Modified game archive; never use in multiplayer.",
        "game": "Zero-K v1.14.10.3 (patched)",
        "index_filename": PACKAGE,
        "index_sha256": hashlib.sha256(original_index.read_bytes()).hexdigest(),
        "indexed_files": len(entries),
        "objects": len(copies),
        "source": "Verified, patched Rapid package from release builder's local game cache",
    }
    (resources / "FRUIT-bundled-game-manifest.json").write_text(
        json.dumps(manifest, indent=2) + "\n")
    return manifest


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path, help="Source Zero-K data directory")
    parser.add_argument("resources", type=Path, help="Staged .app Contents/Resources")
    args = parser.parse_args()
    print(json.dumps(seed(args.data, args.resources), indent=2))
