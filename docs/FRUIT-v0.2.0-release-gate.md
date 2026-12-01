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

## Committed v0.2.0 offline packaging files
- `port-source/scripts/seed-fruit-december.py`: parses the December Rapid index, verifies each object and required Lua/GLSL patch markers, and seeds only the package and its pool into public defaults.
- `port-source/scripts/build-app.py`: opt-in `FRUIT_OFFLINE_RC=1` and `FRUIT_DECEMBER_DATA_DIR` branch; refuses mixing the offline bundle with a production Sparkle key; runs the seeder before app code signing.
- `port-source/scripts/check-fruit-v020-bundle.py`: validates staged app version, offline-only metadata, required patches, sanitized first-launch defaults, optional full game pool checksums.
- `port-source/scripts/build-fruit-v020-offline.sh`: rebuilds app and DMG, mounts the exact DMG, checks signing and entire Rapid pool, and writes a uniquely named test artifact. It does not publish a release.
- Run `bash scripts/build-fruit-v020-offline.sh` from `port-source/` on Apple Silicon with the already patched December Rapid cache present. This creates an **offline** candidate, not a production-signable public distribution.

## Maintainer test-scope sign-off — 2026-12-01
**Approved to proceed to final packaging and signing.** The maintainer has accepted v0.2.0 without requiring an actively played, synchronized multiplayer match before release. Do not represent that test as passed.

Evidence reported by the maintainer:
- Clean second-macOS-user environment: the bundled December game launches and works as intended.
- December game version, UI shaders, factory plates, ARM64 economy cables, and commander portraits work in gameplay.
- Live multiplayer lobby discovery and spectating succeeded; features appeared functional in spectator mode.
- Rebuilt from-source offline DMG passed integrity validation; SHA-256: `611d8baacd388f8ee8e1d08209a9e8fb1cb1e8ee98ccb38b7ce16930e1819137`.

**Known untested behavior:** Participating as a player in a synchronized multiplayer match, including archive identity/checksum interactions and desynchronization over a full match. Spectating is not equivalent to testing that behavior.

**Scope of this sign-off:** Gameplay/installation acceptance for the tested *offline-only candidate*, not blanket certification of multiplayer compatibility, installer signing, Sparkle updates, or the old GitHub draft. Any public release must disclose the untested multiplayer behavior and use an artifact that matches the bundled candidate; do not publish an older DMG.

## Publication gates
- [x] Working local December skirmish: UI shaders, factory plates, cables, Tab/share-menu portraits reported working by maintainer.
- [x] Bundled offline DMG first-launch tested on a separate macOS user account.
- [x] Commit an opt-in release-candidate bundling recipe with checksum and patch-presence checks.
- [ ] Move the modified Rapid game content to reproducible, redistributable build inputs **independent of the maintainer's local Rapid cache**, and decide game-content update policy.
- [x] Record maintainer acceptance to skip a played multiplayer match; lobby discovery and spectator mode passed. Full multiplayer synchronization is **untested**.
- [ ] Decide and document the actual release multiplayer policy. Modified game content under the official Zero-K name must **not** be assumed compatible with regular multiplayer; the tested candidate is offline-only.
- [ ] Produce a clean production build with release CalVer + monotonic CFBundleVersion and Sparkle public key. Sign the matching DMG/appcast with the existing private Ed25519 key; never commit that key.
- [ ] Mount the **exact final signed DMG** and perform a fresh-account install, skirmish, graphics, Tab, and cable smoke test.
- [ ] Confirm the final asset SHA256, appcast enclosure bytes/signature, release tag/source commit, licensing/redistribution notices, and update behavior.
- [ ] Replace **all** stale draft assets together only after the above gates pass, then publish with an accurate offline/multiplayer statement.

## Current conclusion
The v0.2.0 **offline candidate** is validated by the maintainer, but the newly committed from-source packaging path still requires a fresh-account smoke test; the existing GitHub draft is **not** the candidate and must remain unpublished until its assets are rebuilt and verified.
