# Capsule index

Shared index of the research capsules produced around Capsule-Maker. The
authoritative versions of the capsules are listed here; Slack is for discussion.

**Status: published** at https://github.com/BigDFT-group/capsules. Each version's
archive is the `release.zip` asset of its tag's GitHub release; `catalog.json`
records the URL and the SHA-256 that `tools/catalog.py fetch` checks.

## Layout

One repository, three kinds of branches (see AGENTS.md for the rules):

```text
main                       this index: catalog.json, capsules/<name>/<version>/ review copies
                           (manifest.json, SUMMARY.md, RECEIVING.md, release.json), tools/
<name>/main                orphan lineage branch: the capsule at the root, one commit per version
<name>/<line>              sibling line of work branched from a parent version
<umbrella>/main            umbrella capsule, components as git subrepos (prototype only)
tag <name>/<version>       a released version; release.zip is the tag's asset
tag <name>/latest          rolling release of the newest approved commit without a version tag
```

In a local clone the archive of each version sits next to its review copies and
is ignored by Git; `tools/catalog.py fetch` restores it and checks its SHA-256.
A release ZIP contains the approved snapshot and the history of its own lineage
only. The catalog pins each version by tag, Capsule-Maker content ID, Git commit
and archive SHA-256.

Kinds: `focused` (one technique or tool), `research` (an investigation),
`umbrella` (a project that combines other capsules), `demo`.

## Use a capsule

```sh
python3 tools/catalog.py fetch 2czpn-vibronic@v1
capsule-maker import-release capsules/2czpn-vibronic/v1/release.zip work/2czpn
capsule-maker verify --integrity-only work/2czpn
capsule-maker resume work/2czpn
```

Inspection never runs bundled code; `verify --trust-code` runs the bundled tests
with your privileges, so read them first.

## Catalog

<!-- catalog:begin -->
| Capsule | Kind | Version | Schema | Records | Review | Parent | Archive |
| --- | --- | --- | --- | ---: | --- | --- | --- |
| [2czpn-vibronic](capsules/2czpn-vibronic/v1/SUMMARY.md) | research | v1 | 1.0 | 26 | william-dawson | — | release-zip `86f2176ddea9` |
| [bigdft-install](capsules/bigdft-install/v1/SUMMARY.md) | focused | v1 | 1.1 | 52 | luigigenovese | — | release-zip `8b876f55b820` |
| [bigdft-install](capsules/bigdft-install/v2/SUMMARY.md) | focused | v2 | 1.1 | 62 | luigigenovese | bigdft-install@v1 | release-zip `aa14eb734a8f` |
| [bigdft-runtime](capsules/bigdft-runtime/v1/SUMMARY.md) | focused | v1 | 1.0 | 4 | codex-agent (automated review; no human review) | — | release-zip `af1c05539e1e` |
| [dmabn-methods](capsules/dmabn-methods/v1/SUMMARY.md) | research | v1 | 1.1 | 19 | giuseppefisicaro | — | release-zip `45c308b73630` |
| [osi2026-6a](capsules/osi2026-6a/v1/SUMMARY.md) | research | v1 | 1.0 | 63 | LiiiiTx | — | release-zip `182bad1bcabf` |
| [osi2026-6a](capsules/osi2026-6a/v2/SUMMARY.md) | research | v2 | 1.1 | 88 | LiiiiTx | osi2026-6a@v1 | release-zip `3bfa83a7c7d0` |
| [osi2026-6a](capsules/osi2026-6a/portability-claude/v1/SUMMARY.md) | research | portability-claude/v1 | 1.1 | 81 | LiiiiTx | osi2026-6a@v1 | release-zip `684c3378df5d` |
| [psolver-periodic](capsules/psolver-periodic/v1/SUMMARY.md) | demo | v1 | 1.0 | 7 | deterministic-fixture-review | — | release-zip `7d3c26118458` |
| [psolver-periodic](capsules/psolver-periodic/v2/SUMMARY.md) | demo | v2 | 1.1 | 15 | deterministic-fixture-review | psolver-periodic@v1 | release-zip `d6ee4a3c05cd` |
| [wise-slack-mcp](capsules/wise-slack-mcp/v1/SUMMARY.md) | focused | v1 | 1.0 | 13 | luigigenovese | — | release-zip `f952f72fb99f` |
<!-- catalog:end -->

See [CONTRIBUTING.md](CONTRIBUTING.md) to add or update a capsule.
