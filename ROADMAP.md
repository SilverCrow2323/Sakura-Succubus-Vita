# Roadmap — Sakura Succubus Vita

## Current verified stage
Static package-integrity validation and a repository-specific project boundary are now tracked. The CI validator checks the SFO signature, PNG headers/dimensions, LiveArea XML structure and local image references. This is a software packaging check, not a Vita boot test.

## Ordered milestones

### M1 — Reproducible package metadata
- Keep exactly one Vita `sce_sys/param.sfo` package root.
- Validate `icon0.png`, `pic0.png`, LiveArea background and startup images.
- Reject missing, malformed or path-escaping LiveArea references.
- Acceptance: `python tools/validate_vita_package.py` and the package-integrity CI job pass.

### M2 — Upstream and runtime provenance
- Record the original game/mod source, the Ren'Py Vita runtime/tool revision and any required user-supplied files.
- Confirm the SFO title ID and the documented `ux0:app/` destination from package metadata.
- Review third-party notices and do not bundle game data without redistribution permission.
- Acceptance: installation instructions, SFO identity and source/license references agree.

### M3 — Real-device integration
- Install the package with VitaShell on a real PS Vita.
- Copy only the documented original-game payload to the verified application path.
- Test first boot, a representative play segment, save/load, suspend/resume and clean exit.
- Record firmware, runtime build, device model and observed performance.
- Acceptance: a reproducible device report exists; automated CI is not substituted for this test.

### M4 — Stable package candidate
- Build the VPK from the verified package tree using the pinned Ren'Py Vita toolchain.
- Attach SHA-256 checksums and release notes describing upstream/runtime versions and known limitations.
- Acceptance: package integrity CI passes, source/license review is complete, and the M3 device report has no unresolved release-blocking issue.

## Release gate and risks
No stable release is declared until the exact app identity, runtime revision and device results are recorded. The main risks are upstream game changes, Ren'Py Vita compatibility, missing original-game files, uncertain third-party asset licenses and hardware-only runtime defects.

## Evening package-validation refinement — 2026-11-28

- The package validator requires the PNG IHDR chunk length to be exactly 13 bytes; a regression test mutates the declared length and verifies rejection.
- Package-integrity workflow [#46181421702](https://github.com/SilverCrow2323/Sakura-Succubus-Vita/actions/runs/46181421702) passed on the updated branch.
- CI validates package structure only. Physical Vita install, LiveArea visual inspection, save/load and suspend/resume remain separate release gates.


## PSF identity integrity gate — 2026-11-29

- [x] Add a regression fixture with two `TITLE_ID` records in one PSF index table.
- [x] Require the package validator to reject duplicate identity keys rather than silently accepting the first or last value.
- [ ] Verify the updated package-validation workflow on this PR head.
- This is host-side structural validation only. VPK installation, LiveArea launch, save behavior, game compatibility and physical PS Vita testing remain unverified; no release version is changed.


## 2026-12-02 — LiveArea filename portability

- [x] Reject Unicode control/format/surrogate characters and non-NFC spellings in referenced LiveArea filenames.
- [x] Enforce a 255-byte UTF-8 filename ceiling and reject leading/trailing whitespace or trailing dot/space aliases.
- [x] Add direct regression coverage for accepted boundary length and malformed Unicode/filename forms.
- [ ] Install and inspect LiveArea on a physical PS Vita; host validation does not establish shell rendering or gameplay compatibility.


## 2026-12-02 — Package root and LiveArea ambiguity regressions

- [x] Add a host regression proving that the validator rejects a symlink used as the package root.
- [x] Add a host regression proving that duplicate LiveArea image references are rejected rather than resolved by document order.
- [ ] Re-run package-integrity CI on this PR head; physical Vita installation and LiveArea rendering remain separate release gates.
