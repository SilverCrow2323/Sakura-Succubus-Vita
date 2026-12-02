# Sakura Succubus — Vita Release Qualification

## Product boundary

This repository tracks the Vita package shell and installation metadata for Sakura Succubus. Original game data remains an external, user-supplied dependency; do not commit or redistribute copyrighted payloads without explicit rights.

## Automated acceptance

- Exactly one SFO package identity with the expected title ID RNPYSS001.
- PSF index and value ranges are valid; duplicate or malformed TITLE_ID entries fail closed.
- PNG signature, IHDR length, IHDR CRC, dimensions and bit-depth/color-type fields are structurally valid.
- LiveArea XML has exactly one background and startup-image reference, each a plain filename resolving inside the package.
- Package files and all path components are regular, non-symlink files.
- Package-integrity CI and the repository's host test suite pass.

## Physical Vita acceptance

Record the Vita model and firmware, VitaShell version, exact VPK SHA-256 and Ren'Py Vita runtime revision. Verify install, LiveArea display, first boot, representative gameplay, save/load, suspend/resume and clean exit. For game data, use the documented user-supplied source path and do not bundle the original payload.

## Release blockers

- Any mismatch between the SFO title ID and the documented ux0:app destination.
- Corrupt or unsupported PNG metadata.
- LiveArea references escaping the contents directory.
- Unresolved game/runtime provenance or redistribution rights.
- Missing physical Vita evidence.

## Target

Target artifact: PS Vita VPK for RNPYSS001, prepared from the verified package tree. Version bump and public release remain unassigned until the physical Vita report and provenance review are complete.
