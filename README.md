# Capsule index

Shared index of the research capsules produced around Capsule-Maker. The
authoritative versions of the capsules are listed here; Slack is for discussion.

**Status: local draft, not published.** Archive URLs are empty until the owner
approves publishing them as release assets.

## Layout

```text
catalog.json                      table of contents (machine-readable)
capsules/<name>/<version>/
    manifest.json SUMMARY.md      review copies extracted from the archive (tracked)
    RECEIVING.md release.json
    release.zip | capsule.zip     the archive itself (gitignored, a release asset)
tools/catalog.py                  add / check / render / fetch
```

A *version* is the Git tag `<name>/<version>` plus its catalog entry. The entry
pins the archive by SHA-256 and the capsule by its Capsule-Maker content ID, so
any mirror (release asset, group server, `file://`) is acceptable.
`release.zip` is a Capsule-Maker release (snapshot plus Git history);
`capsule.zip` is a plain snapshot for capsules that have no release yet.

Kinds: `focused` (one technique or tool), `research` (an investigation),
`umbrella` (a research project that `requires` other capsules), `demo`.
Parents (lineage from the manifest) and `requires` (explicit dependencies)
are both pinned by content ID.

## Use a capsule

```sh
python3 tools/catalog.py fetch 2czpn-vibronic@v1
capsule-maker import-release capsules/2czpn-vibronic/v1/release.zip work/2czpn
capsule-maker verify --integrity-only work/2czpn
capsule-maker resume work/2czpn
```

Use `capsule-maker import` instead of `import-release` for a `capsule.zip`.
Inspection never runs bundled code; `verify --trust-code` runs the bundled tests
with your privileges, so read them first.

## Catalog

<!-- catalog:begin -->
| Capsule | Kind | Version | Schema | Records | Review | Parent | Archive |
| --- | --- | --- | --- | ---: | --- | --- | --- |
| [2czpn-vibronic](capsules/2czpn-vibronic/v1/SUMMARY.md) | research | v1 | 1.0 | 26 | william-dawson | — | release-zip `86f2176ddea9` |
| [bigdft-runtime](capsules/bigdft-runtime/v1/SUMMARY.md) | focused | v1 | 1.0 | 4 | codex-agent (automated review; no human review) | — | capsule-zip `677ed2755dd6` |
| [osi2026-6a-portability-claude](capsules/osi2026-6a-portability-claude/v1/SUMMARY.md) | research | v1 | 1.1 | 81 | LiiiiTx | osi2026-6a-triplet@v1 | capsule-zip `ce035b221352` |
| [osi2026-6a-triplet](capsules/osi2026-6a-triplet/v1/SUMMARY.md) | research | v1 | 1.0 | 63 | LiiiiTx | — | capsule-zip `3efb8a306f7d` |
| [osi2026-6a-triplet](capsules/osi2026-6a-triplet/v2/SUMMARY.md) | research | v2 | 1.1 | 88 | LiiiiTx | osi2026-6a-triplet@v1 | capsule-zip `97ade5e606a5` |
| [psolver-periodic](capsules/psolver-periodic/v1/SUMMARY.md) | demo | v1 | 1.0 | 7 | deterministic-fixture-review | — | release-zip `7d3c26118458` |
| [psolver-periodic](capsules/psolver-periodic/v2/SUMMARY.md) | demo | v2 | 1.1 | 15 | deterministic-fixture-review | psolver-periodic@v1 | release-zip `d6ee4a3c05cd` |
<!-- catalog:end -->

See [CONTRIBUTING.md](CONTRIBUTING.md) to add or update a capsule.
