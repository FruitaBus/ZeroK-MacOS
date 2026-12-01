# F.R.U.I.T. v0.2.0 — release gate (2026-12-01)

Status: **Clean-user bundled offline candidate passed on a separate macOS account; public release NOT yet verified.**

## Reproducible baseline
- macOS Apple Silicon, macOS 26+; tested game content: Zero-K v1.14.10.3.
- Recoil sampler validation and factory ground-plate fallback applied by `scripts/apply-recoil-graphics-fixes.py` and rebuilt into the app.
- ARM64 economy cable fallback and Tab/share-menu commander portraits were applied to the **writable Rapid game cache**, not included by the ordinary `scripts/build-app.sh` + `scripts/build-dmg.sh` release pipeline.
- Successful clean-user test used an **offline-only bundled DMG** created by `FRUIT_Bundle_December_RC.py` with the patched .sdp index and referenced pool objects seeded under `Contents/Resources/defaults/`. That candidate was **ad-hoc signed**, removed Sparkle update configuration, and is not the production-signed artifact.

## Do not publish existing draft as-is
Draft release `202612.01.0` (ID `464365747`) already contains an older `Zero-K-macOS-arm64.dmg` and `appcast.xml` dated before the successful bundled candidate. These files are **not** the tested bundled installer. The draft's tag/source and Sparkle feed MUST match the final uploaded DMG bytes and code; merely swapping a DMG would leave an invalid Sparkle signature.
Do not move the current draft tag or publish it until the final artifact, appcast, source and checksums are reconciled.

## Publication gates
- [x] Working local December skirmish: UI shaders, factory plates, cables, Tab/share-menu portraits reported working by maintainer.
- [x] Bundled offline DMG first-launch tested on a separate macOS user account.
- [ ] Package the same tested game fixes reproducibly **from committed source** (not the maintainer's private Rapid cache) and decide how game-content updates interact with the seeded package.
- [ ] Decide and document the multiplayer policy. Modified game content under the official Zero-K name must **not** be assumed compatible with regular multiplayer; the tested candidate is offline-only.
- [ ] Produce a clean production build with release CalVer + monotonic CFBundleVersion and Sparkle public key. Sign the matching DMG/appcast with the existing private Ed25519 key; never commit that key.
- [ ] Mount the **exact final signed DMG** and perform a fresh-account install, skirmish, graphics, Tab, and cable smoke test.
- [ ] Confirm the final asset SHA256, appcast enclosure bytes/signature, release tag/source commit, licensing/redistribution notices, and update behavior.
- [ ] Replace **all** stale draft assets together only after the above gates pass, then publish with an accurate offline/multiplayer statement.

## Current conclusion
The v0.2.0 **offline candidate** is validated; the existing GitHub draft is **not** the candidate and must remain unpublished until its assets are rebuilt and verified.
