# Contributing a capsule

1. Produce and approve the capsule with Capsule-Maker. Prefer a release
   (`capsule-maker release <capsule-git-repo> --ref <branch> --output release.zip`)
   so that its history travels with it; a plain capsule ZIP is accepted.
2. Choose a name (lowercase, hyphens) and the next version (`v1`, `v2`, ...).
   A child capsule (`capsule-maker extend`) is a new version of the same name,
   or a new name when it is a separate line of work (for example a portability
   check); the catalog records the parent either way.
3. Add it (needs `capsule-maker` installed):

   ```sh
   python3 tools/catalog.py add <name> <version> <archive> --kind <kind> \
       --source "<where it comes from>" [--requires <name>@<version> ...]
   python3 tools/catalog.py check
   ```

   `add` imports the archive into a temporary directory and runs
   `capsule-maker verify --integrity-only`; it never runs bundled code.
4. Open a pull request with the tracked files (`catalog.json`, `README.md`,
   `capsules/<name>/<version>/*` except the archive). Reviewers read the
   `SUMMARY.md` and `manifest.json` diff.
5. After merge, a maintainer tags `<name>/<version>`, uploads the archive as
   the release asset of that tag and records its URL in `catalog.json`.

Rules

- Never rewrite a published version: archives are pinned by SHA-256. Fix
  mistakes with a new version that supersedes the old records.
- Releases are kept for checkpoints and for the latest state only: every
  version tag keeps its release; an approved commit without a version tag is
  published as the rolling release `<name>/latest`, replaced at the next commit.
  This avoids one release per commit.
- Unreviewed capsules may be listed; the README marks them **unreviewed**.
- Keep private, unlicensed or credential material out of capsules and out of
  this repository; large data goes in `external_artifacts` with checksums.
