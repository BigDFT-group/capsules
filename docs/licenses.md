---
layout: default
title: Choosing a license for a capsule
---

# Choosing a license for a capsule

Each capsule can carry its own license, chosen by its authors and reviewers when the
capsule is approved. This page explains, in plain language, what the common choices
mean in practice, and what they imply when capsules are combined in an
[umbrella](index.html#umbrella-capsules).

> This is practical guidance, not legal advice. When the material comes from a
> contract, a third party or an unpublished collaboration, ask its owners or your
> institution before choosing.

## What a capsule contains

A capsule mixes three kinds of material, and licenses are written for one kind or another:

- **text and knowledge**: records, summaries, procedures. Creative Commons licenses are made for these.
- **data**: evidence, logs, small result files. Creative Commons (or CC0) licenses fit them.
- **code**: scripts, tests, small tools. Software licenses (MIT, BSD, Apache, GNU GPL family) are made for code.

A capsule can therefore declare a combination, written as an
[SPDX expression](https://spdx.org/licenses/), for example `CC-BY-4.0 AND MIT`: CC-BY
for the text and data, MIT for the scripts.

## What each license means in practice

| License (SPDX id) | For | In one sentence |
| --- | --- | --- |
| `CC0-1.0` | text, data | Anyone may do anything with it, without even citing you; you give up your rights as far as the law allows. |
| `CC-BY-4.0` | text, data | Anyone may reuse, adapt and redistribute it, also commercially, as long as they credit the authors. |
| `CC-BY-SA-4.0` | text, data | Like CC-BY, but adapted versions must be shared under the same license ("share-alike"). |
| `CC-BY-NC-4.0` | text, data | Reuse with credit only for non-commercial purposes; companies, and some funders' open-access rules, cannot use it. |
| `MIT`, `BSD-3-Clause` | code | Anyone may use, modify and redistribute the code, also in closed products, as long as the copyright notice is kept. |
| `Apache-2.0` | code | Like MIT, plus an explicit patent grant and a NOTICE file to keep; it cannot be mixed into GPL-2.0-only code. |
| `GPL-3.0-or-later` | code | Anyone may use and modify the code, but whoever distributes a modified or combined program must release its source under the GPL as well ("copyleft"). |
| `GPL-2.0-only` | code | The same copyleft idea in the older version 2; it cannot be combined with GPL-3.0-only or Apache-2.0 code. `GPL-2.0-or-later` avoids that restriction. |
| `LGPL-3.0-or-later` | code (libraries) | Changes to the library itself must stay LGPL, but other programs may use or link it under their own license ("weak copyleft"). |
| `AGPL-3.0-or-later` | code | Like GPL-3.0, plus: offering the program to others as a network service counts as distributing it, so its source must be offered to those users. |

Two practical notes for our community:

- Scripts that copy or modify parts of a GPL code (for example extracted from a GPL
  scientific package) must stay under that GPL version. Scripts that only call a
  program, or read its outputs, can be licensed freely.
- For text and data, CC-BY-4.0 keeps the material reusable and still guarantees credit.
  CC-BY-NC looks protective but blocks many legitimate uses; prefer it only when a
  partner requires it.

## Impact on umbrella capsules

An umbrella release is one ZIP that contains copies of its child capsules next to
the umbrella's own records and scripts. Each child keeps its own license inside the
umbrella.

**For a capsule used as a child:**

- Its license travels with its copy. The umbrella must keep the child's license and
  credit notices unchanged.
- Being included in an umbrella does not change the child's license.

**For the umbrella itself:**

- The umbrella declares a license for its own parts and lists the licenses of its
  children (in the future, the catalog and Capsule-Maker will show both).
- Placing an *unmodified* child next to other material is a collection ("mere
  aggregation" in GPL terms), so a share-alike or copyleft child does not force its
  license onto the umbrella's own parts.
- If the umbrella *modifies or merges* a child's content (edits its scripts, merges its
  records into new ones), the result is an adaptation and must follow the child's
  license. Share-alike (CC-BY-SA) and copyleft (GPL) children then impose their
  license on that combined part.

| Child license | Constraint on the umbrella |
| --- | --- |
| CC0, CC-BY, MIT, BSD, Apache-2.0 | None beyond keeping the credit and notices. |
| CC-BY-SA, GPL, LGPL, AGPL | None while the child is kept unmodified; any merged or modified part must use the same license. |
| CC-BY-NC | The umbrella ZIP contains non-commercial material, so the whole bundle can in practice only be redistributed non-commercially. |
| GPL-2.0-only with GPL-3.0 or Apache-2.0 code | Never merge these codes into one program; keep them in separate components. |
| CC-BY-SA-4.0 text with GPL-3.0 code | CC-BY-SA-4.0 material may be relicensed into GPL-3.0, but not the reverse; keep them separate unless the result is GPL-3.0. |

**Practical recommendation.** For capsules meant to be reused as children:
- use permissive licenses, CC-BY-4.0 for text and data and MIT or BSD for scripts;
- or keep GPL code as an unmodified child that others combine without merging.

Avoid NC for anything meant to be widely combined.

*Status: being defined.* Capsule-Maker will ask for the license at approval time. The
licenses of the versions published before that are recorded in the catalog by their
reviewers.
