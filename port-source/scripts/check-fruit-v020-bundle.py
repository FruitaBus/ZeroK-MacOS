#!/usr/bin/env python3
"""Fail-closed audit for the tested F.R.U.I.T. December offline bundle.

Usage: python3 scripts/check-fruit-v020-bundle.py path/to/Zero-K.app
This checks a STAGED .app, not the developer's writable Zero-K cache.
"""
from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import plistlib
from pathlib import Path
import re
import struct
import sys

PACKAGE = "ea34cf7623f03a43a2ab5f263f00e849.sdp"
REQUIRED = {
    "luarules/gadgets/gfx_overdrive_cables.lua": b"arm64CableFallback",
    "luarules/gadgets/shaders/gfx_overdrive_cables_fallback.vert.glsl": b"void main",
    "luarules/gadgets/shaders/gfx_overdrive_cables_fallback.frag.glsl": b"void main",
    "luaui/widgets/gui_chili_share.lua": b"[FRUIT Avatar v3]",
    "modinfo.lua": b"Zero-K",
}


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def read_index(path: Path) -> dict[str, tuple[bytes, int]]:
    with gzip.open(path, "rb") as reader:
        data = reader.read()
    result = {}
    offset = 0
    while offset < len(data):
        length = data[offset]
        offset += 1
        require(0 < length <= 255 and offset + length + 24 <= len(data),
                "Invalid/truncated Rapid index")
        name = data[offset:offset + length].decode("utf-8")
        offset += length
        digest = data[offset:offset + 16]
        offset += 16
        _crc, size = struct.unpack_from(">II", data, offset)
        offset += 8
        relative = Path(name)
        require(not relative.is_absolute() and ".." not in relative.parts
                and "\\" not in name, "Unsafe Rapid filename: " + name)
        key = name.casefold()
        require(key not in result, "Duplicate archive path: " + name)
        result[key] = (digest, size)
    require(len(result) > 1000, "Implausibly small December game index")
    return result


def audit(app: Path, *, full: bool) -> dict:
    info = app / "Contents/Info.plist"
    require(info.is_file(), "Missing application Info.plist")
    plist = plistlib.loads(info.read_bytes())
    require(plist.get("CFBundleIdentifier") == "org.zerok.macos",
            "Unexpected application identity")
    require(plist.get("CFBundleShortVersionString") in {"0.2.0", "202612.01.0"},
            "Unexpected v0.2.0 app version")
    # The tested bundle is OFFLINE-ONLY and must not advertise a signed update
    # channel or enable the normal updater until the production flow is ready.
    require(not plist.get("SUPublicEDKey") and not plist.get("SUFeedURL"),
            "Offline candidate unexpectedly contains production Sparkle settings")
    defaults = app / "Contents/Resources/defaults"
    index = defaults / "packages" / PACKAGE
    require(index.is_file() and not index.is_symlink(),
            "Missing REAL bundled December .sdp (not a symlink)")
    entries = read_index(index)
    checked = 0
    for name, (digest, size) in entries.items():
        if not full and name not in REQUIRED:
            continue
        hexhash = digest.hex()
        pool = defaults / "pool" / hexhash[:2] / (hexhash[2:] + ".gz")
        require(pool.is_file() and not pool.is_symlink(),
                "Missing bundled game pool object for " + name)
        with gzip.open(pool, "rb") as reader:
            content = reader.read()
        require(len(content) == size and hashlib.md5(content).digest() == digest,
                "Corrupt pool object: " + name)
        if name in REQUIRED:
            require(REQUIRED[name] in content, "Missing required patch: " + name)
        checked += 1
    for name in REQUIRED:
        require(name in entries, "Missing expected game file: " + name)
    # Never distribute developer credentials or a copied user's game settings.
    # Public app defaults legitimately include chobby_config.json,
    # springsettings.cfg and LuaUI/Config. Reject only user-generated data.
    for forbidden in ("Saves", "demos", "chatLogs", "log", "infolog.txt",
                      "rapid", "cache", "screenshots", "playerinfo.json"):
        require(not (defaults / forbidden).exists(),
                "Personal/writable game data found in bundle: " + forbidden)
    manifest = app / "Contents/Resources/FRUIT-bundled-game-manifest.json"
    require(manifest.is_file(), "Missing release-bundle manifest")
    metadata = json.loads(manifest.read_text())
    require(metadata.get("index_sha256") == hashlib.sha256(index.read_bytes()).hexdigest(),
            "Bundled Rapid index differs from manifest")
    require(metadata.get("index_filename") == PACKAGE,
            "Incorrect game index in manifest")
    require("offline" in metadata.get("purpose", "").lower(),
            "Offline-only restriction missing from manifest")
    return {
        "app_version": plist["CFBundleShortVersionString"],
        "rapid_index_sha256": metadata["index_sha256"],
        "indexed_files": len(entries),
        "verified_pool_objects": checked,
        "full_pool_scan": full,
        "offline_only": True,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("app", type=Path)
    parser.add_argument("--full", action="store_true",
                        help="Read and verify every compressed game object")
    args = parser.parse_args()
    try:
        result = audit(args.app, full=args.full)
        print(json.dumps(result, indent=2))
        print("PASS: bundled December offline release-candidate integrity")
    except (ValueError, OSError, EOFError) as exc:
        print("STOP: " + str(exc), file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
