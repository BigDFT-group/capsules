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
```

The manifest parent of a lineage commit is the `capsule_id` of its Git parent
commit. The tag points at the commit recorded in release.json and catalog.json.

## Invariants

1. A lineage branch contains only approved snapshots, exactly the capsule files.
2. A new version is a child commit on the same branch; a different line of work is
   a new branch from the parent commit.
3. Never move, delete or rewrite tags or published releases. No force push, no rebase.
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
