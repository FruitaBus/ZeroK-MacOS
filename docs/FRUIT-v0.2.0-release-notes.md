# Zero-K macOS, Now F.R.U.I.T. v0.2.0

*Fans of Reckless Units and Irrational Tactics*

Unofficial experimental Zero-K port for Apple Silicon Macs running macOS 26 or newer.

## December game integration
- Bundled Zero-K **v1.14.10.3** into the validated **offline release candidate**. First launch seeds the new user's game content without re-downloading this exact game version.
- ARM64 economy cables: fallback renderer for macOS hardware without usable geometry shaders.
- Tab/player-sharing menu: commander portrait fallback when lobby avatar metadata is unavailable.
- Recoil UI GLSL sampler-validation repair.
- Experimental factory ground-plate rendering repair.

## Validation
A bundled offline-only candidate was tested successfully using a separate macOS user account without copying settings or game cache from the developer account. The final production-signed artifact has **not** been verified.

## Restrictions — DO NOT OMIT
**The currently tested bundle is OFFLINE ONLY.** Its cable and avatar changes modify the original Zero-K game package, and multiplayer compatibility has not been established. Do not use the modified package in ranked, public, or network matches.

## Public release status
The existing GitHub draft `202612.01.0` still contains an older DMG and Sparkle feed. The assets must not be published until a matching, correctly versioned, verified signed DMG + feed + source bundle is prepared. The opt-in offline builder intentionally disables the production update channel.

## Credits
Zero-K, Recoil, Chobby, ZkMacOS and other upstream authors and contributors retain their respective licenses and credit. This is an independent, unsupported experimental port.
