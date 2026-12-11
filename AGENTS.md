# Rules for agents working in this repository

Full explanation with diagrams: Capsule-Maker documentation, page
"Shared capsule repository" (docs/capsule-repository.md).

## Structure

```text
main                              index: catalog.json, capsules/<name>/<version>/ review copies,
                                  README, CONTRIBUTING, tools/catalog.py (archives gitignored)
<name>/main                       orphan lineage branch: one capsule snapshot at the root,
                                  one commit = one approved version
<name>/<line>                     sibling line of work, branched from the parent version commit
<umbrella>/main                   umbrella: components in subdirectories via git subrepo (prototype)
tag <name>/<version>              a released version; its release ZIP is the tag's asset
tag <name>/latest                 rolling release of an approved head without a version tag
```

The manifest parent of a lineage commit is the `capsule_id` of its Git parent
commit. The tag points at the commit recorded in release.json and catalog.json.

## Invariants

1. A lineage branch contains only approved snapshots, exactly the capsule files.
2. A new version is a child commit on the same branch; a different line of work is
   a new branch from the parent commit.
3. Never move, delete or rewrite version tags or their releases. No force push, no rebase.
   Release retention: a version tag is a checkpoint kept for good with its release; an
   approved lineage head without a version tag is published only as the rolling release
   `<name>/latest`, the one tag and release that are replaced when the head moves. Do not
   create one release per commit; ask the owner whether a commit deserves a version tag.
4. Approval is a human act: never run `capsule-maker approve` for someone, never edit
   a manifest's `review` field.
5. Umbrellas only `git subrepo clone` and `git subrepo pull`. Never `git subrepo push`
   capsule files, never edit files inside a component directory.
6. `main` changes only through `tools/catalog.py add` and documentation edits.
7. Do not commit archives; they are release assets.
8. Never push, create remote tags or upload assets without the project owner's
   explicit approval for that action.
9. Never run bundled capsule code during inspection.

## Checks

| Before | Run |
| --- | --- |
| committing a snapshot | it is approved; `capsule-maker verify --integrity-only <snapshot>` passes |
| tagging | `git archive <branch> \| tar -x -C /tmp/check` then `verify --integrity-only /tmp/check` |
| releasing | `capsule-maker release . --ref <branch> --output <zip>` (it re-imports the snapshot) |
| committing on main | `python3 tools/catalog.py check` reports 0 errors |
| an umbrella commit | `git subrepo status`: each component at a catalogued child commit |
| any push | owner approval; list the branches and tags the push creates |

## Publish a new capsule (from any machine)

Remote: `https://github.com/BigDFT-group/capsules`. Version archives are GitHub release
assets named `release.zip`, at `https://github.com/BigDFT-group/capsules/releases/download/<name>/<version>/release.zip`.

1. The capsule directory is approved by a human (`capsule-maker approve`, never by the agent)
   and `capsule-maker verify --integrity-only DIR` passes.
2. `git clone https://github.com/BigDFT-group/capsules.git && cd capsules`
3. First version, a new lineage: `git switch --orphan <name>/main`. Copy exactly the snapshot
   files to the root, `capsule-maker verify --integrity-only .`, then `git add -A` and
   `git commit -m "<name> v1: <objective>"`.
   Next version: `git switch <name>/main`, replace the files with the approved child snapshot
   (made with `capsule-maker extend` from the previous version), commit. A different line of
   work: `git switch -c <name>/<line> <name>/v<k>`.
4. `git tag <name>/v<n>`, then `capsule-maker release . --ref <name>/main --output /tmp/<name>-v<n>.zip`.
5. `git switch main`, then
   `python3 tools/catalog.py add <name> v<n> /tmp/<name>-v<n>.zip --kind <kind> --title "..." --source "..."`
   (add `--requires NAME@VERSION` when needed). `python3 tools/catalog.py check` must report
   0 errors. Commit on main.
6. Only with the owner's explicit approval for this push, list the refs it creates, then:
   - `git push origin main <name>/main <name>/v<n>`
   - `gh release create <name>/v<n> "capsules/<name>/v<n>/release.zip#release.zip" --repo BigDFT-group/capsules --verify-tag`
   - `python3 tools/catalog.py set-url <name>@v<n> https://github.com/BigDFT-group/capsules/releases/download/<name>/v<n>/release.zip`
   - `python3 tools/catalog.py check`, commit, `git push origin main`.

Without push rights, push the lineage branch and the main commit to a fork and open a pull
request; the owner creates the tag and the release.
