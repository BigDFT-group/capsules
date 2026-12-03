#!/usr/bin/env python3
"""Maintain the capsule index: catalog.json, per-version review files, local archives.

Commands
  add NAME VERSION ARCHIVE --kind KIND [--title T] [--source S] [--requires NAME@VERSION ...]
      Verify ARCHIVE with Capsule-Maker (import + integrity check, bundled code is
      never run), copy it into capsules/NAME/VERSION/ (gitignored) and extract the
      reviewable text files next to it, then record the version in catalog.json.
  check
      Check catalog.json against the tracked files, the local archives (if present),
      parent and dependency references, and the generated README table.
  render
      Regenerate the README table from catalog.json.
  fetch NAME@VERSION
      Make the archive available locally: keep it if present and matching, otherwise
      download it from the recorded HTTPS URL and check its SHA-256.
  set-url NAME@VERSION URL
      Record the HTTPS URL of a published archive (the release asset of the tag).
      Only after the owner approved publishing it; the SHA-256 stays the reference.

`add` needs the capsule-maker package (it computes content IDs and verifies);
`check`, `render` and `fetch` use only the standard library.
"""
import argparse
import hashlib
import io
import json
import pathlib
import subprocess
import sys
import tempfile
import urllib.request
import zipfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
CATALOG = ROOT / "catalog.json"
README = ROOT / "README.md"
KINDS = ("focused", "research", "umbrella", "demo")
REVIEW_FILES = ("manifest.json", "SUMMARY.md", "RECEIVING.md")
ARCHIVES = {"release-zip": "release.zip", "capsule-zip": "capsule.zip"}
MAX_JSON = 2 * 1024**2
BEGIN, END = "<!-- catalog:begin -->", "<!-- catalog:end -->"


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def load_catalog():
    return json.loads(CATALOG.read_text(encoding="utf-8"))


def save_catalog(cat):
    cat["capsules"].sort(key=lambda c: c["name"])
    CATALOG.write_text(json.dumps(cat, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def read_member(z, name):
    info = z.getinfo(name)
    if info.file_size > MAX_JSON * 10:
        raise SystemExit(f"{name}: too large to read ({info.file_size} bytes)")
    return z.read(name)


def open_archive(path):
    """Return (format, snapshot ZipFile, release.json dict or None)."""
    z = zipfile.ZipFile(path)
    names = set(z.namelist())
    if {"release.json", "capsule.zip", "capsule.bundle", "README.md"} == names:
        rel = json.loads(read_member(z, "release.json"))
        inner = zipfile.ZipFile(io.BytesIO(z.read("capsule.zip")))
        return "release-zip", inner, rel
    if "manifest.json" in names:
        return "capsule-zip", z, None
    raise SystemExit(f"{path}: neither a Capsule-Maker release nor a capsule ZIP")


def find(cat, name):
    return next((c for c in cat["capsules"] if c["name"] == name), None)


def find_version(cat, ref):
    name, _, version = ref.partition("@")
    cap = find(cat, name)
    ver = cap and next((v for v in cap["versions"] if v["version"] == version), None)
    if not ver:
        raise SystemExit(f"unknown capsule version {ref}")
    return cap, ver


def by_capsule_id(cat):
    return {v["capsule_id"]: (c["name"], v["version"]) for c in cat["capsules"] for v in c["versions"]}


def cmd_add(a):
    from capsule_maker.release import _capsule_id  # content ID as Capsule-Maker defines it

    archive = pathlib.Path(a.archive).resolve()
    fmt, snap, rel = open_archive(archive)
    manifest = json.loads(read_member(snap, "manifest.json"))
    # Gate: Capsule-Maker import + integrity verification; bundled tests are not run.
    with tempfile.TemporaryDirectory() as tmp:
        dest = pathlib.Path(tmp) / "c"
        cmd = "import-release" if fmt == "release-zip" else "import"
        for args in ([cmd, str(archive), str(dest)], ["verify", "--integrity-only", str(dest)]):
            r = subprocess.run(["capsule-maker", *args], capture_output=True, text=True)
            if r.returncode:
                raise SystemExit(f"capsule-maker {args[0]} failed:\n{r.stdout}{r.stderr}")
        report = json.loads(r.stdout)
        if report.get("integrity") is not True:
            raise SystemExit(f"integrity check failed: {report}")
    cat = load_catalog()
    cid = _capsule_id(manifest)
    if cid in by_capsule_id(cat):
        raise SystemExit(f"{cid} is already catalogued as {by_capsule_id(cat)[cid]}")
    vdir = ROOT / "capsules" / a.name / a.version
    vdir.mkdir(parents=True, exist_ok=True)
    target = vdir / ARCHIVES[fmt]
    target.write_bytes(archive.read_bytes())
    for f in REVIEW_FILES:
        if f in snap.namelist():
            (vdir / f).write_bytes(read_member(snap, f))
    if rel:
        (vdir / "release.json").write_text(json.dumps(rel, indent=2) + "\n", encoding="utf-8")
    parent_id = (manifest.get("parent") or {}).get("capsule_id")
    parent = None
    if parent_id:
        hit = by_capsule_id(cat).get(parent_id)
        parent = {"capsule_id": parent_id, "ref": f"{hit[0]}@{hit[1]}" if hit else None}
    review = manifest.get("review")
    for req in a.requires:
        find_version(cat, req)
    entry = {
        "version": a.version,
        "tag": f"{a.name}/{a.version}",
        "capsule_id": cid,
        "schema_version": manifest["schema_version"],
        "parent": parent,
        "requires": [{"ref": r, "capsule_id": find_version(cat, r)[1]["capsule_id"]} for r in a.requires],
        "records": len(manifest.get("records", [])),
        "review": {"reviewer": review["reviewer"], "reviewed_at": review.get("reviewed_at")} if review else None,
        "archive": {
            "format": fmt,
            "path": str(target.relative_to(ROOT)),
            "sha256": sha256(target),
            "size": target.stat().st_size,
            "url": None,
        },
        "release": {k: rel[k] for k in ("release_version", "git_ref", "git_commit")} if rel else None,
        "git_commit": rel["git_commit"] if rel else None,
        "source": a.source,
    }
    cap = find(cat, a.name)
    if not cap:
        cap = {"name": a.name, "kind": a.kind, "title": a.title or manifest["goal"].get("objective", a.name),
               "tags": manifest["goal"].get("tags", []), "versions": []}
        cat["capsules"].append(cap)
    if any(v["version"] == a.version for v in cap["versions"]):
        raise SystemExit(f"{a.name}@{a.version} already exists")
    cap["versions"].append(entry)
    save_catalog(cat)
    render(cat)
    print(f"added {a.name}@{a.version} {cid}")


def render(cat):
    rows = ["| Capsule | Kind | Version | Schema | Records | Review | Parent | Archive |",
            "| --- | --- | --- | --- | ---: | --- | --- | --- |"]
    for c in cat["capsules"]:
        for v in c["versions"]:
            rv = v["review"]["reviewer"] if v["review"] else "**unreviewed**"
            par = (v["parent"] or {}).get("ref") or ("external" if v["parent"] else "—")
            rows.append(f"| [{c['name']}](capsules/{c['name']}/{v['version']}/SUMMARY.md) | {c['kind']} | "
                        f"{v['version']} | {v['schema_version']} | {v['records']} | {rv} | {par} | "
                        f"{v['archive']['format']} `{v['archive']['sha256'][:12]}` |")
    table = "\n".join(rows)
    text = README.read_text(encoding="utf-8")
    head, _, rest = text.partition(BEGIN)
    _, _, tail = rest.partition(END)
    new = f"{head}{BEGIN}\n{table}\n{END}{tail}"
    if new != text:
        README.write_text(new, encoding="utf-8")
    return new == text


def cmd_render(_):
    render(load_catalog())


def cmd_check(_):
    cat = load_catalog()
    errors, notes = [], []
    ids = by_capsule_id(cat)
    for c in cat["capsules"]:
        if c["kind"] not in KINDS:
            errors.append(f"{c['name']}: unknown kind {c['kind']}")
        for v in c["versions"]:
            ref = f"{c['name']}@{v['version']}"
            vdir = ROOT / "capsules" / c["name"] / v["version"]
            if not (vdir / "manifest.json").is_file():
                errors.append(f"{ref}: tracked manifest.json missing")
                continue
            if (v["parent"] or {}).get("capsule_id") and v["parent"]["capsule_id"] not in ids:
                notes.append(f"{ref}: parent {v['parent']['capsule_id'][:19]} is not catalogued")
            for r in v["requires"]:
                if ids.get(r["capsule_id"]) != tuple(r["ref"].split("@")):
                    errors.append(f"{ref}: requirement {r['ref']} does not match its capsule_id")
            tagged = git_tag_commit(v["tag"])
            if v.get("git_commit") and tagged and tagged != v["git_commit"]:
                errors.append(f"{ref}: tag {v['tag']} points to {tagged[:10]}, catalog says {v['git_commit'][:10]}")
            elif v.get("git_commit") and not tagged:
                notes.append(f"{ref}: tag {v['tag']} not present in this clone")
            arc = ROOT / v["archive"]["path"]
            if not arc.is_file():
                notes.append(f"{ref}: archive not present locally (run: fetch {ref})")
                continue
            if sha256(arc) != v["archive"]["sha256"]:
                errors.append(f"{ref}: archive SHA-256 mismatch")
                continue
            _, snap, rel = open_archive(arc)
            if read_member(snap, "manifest.json") != (vdir / "manifest.json").read_bytes():
                errors.append(f"{ref}: tracked manifest.json differs from the archive")
            if rel and rel["capsule_id"] != v["capsule_id"]:
                errors.append(f"{ref}: release.json capsule_id differs from the catalog")
    if not render(cat):
        errors.append("README table was out of date (regenerated; review and commit it)")
    for n in notes:
        print("note:", n)
    for e in errors:
        print("ERROR:", e)
    print(f"{sum(len(c['versions']) for c in cat['capsules'])} versions, {len(errors)} errors")
    return 1 if errors else 0


def git_tag_commit(tag):
    r = subprocess.run(["git", "-C", str(ROOT), "rev-parse", "--verify", "-q", f"refs/tags/{tag}^{{commit}}"],
                       capture_output=True, text=True)
    return r.stdout.strip() or None


def cmd_fetch(a):
    cat = load_catalog()
    _, v = find_version(cat, a.ref)
    arc = ROOT / v["archive"]["path"]
    if arc.is_file() and sha256(arc) == v["archive"]["sha256"]:
        print(f"{arc.relative_to(ROOT)}: present and verified")
        return 0
    url = v["archive"]["url"]
    if not url or not url.startswith("https://"):
        raise SystemExit(f"{a.ref}: no HTTPS URL recorded; the archive has not been published")
    part = arc.with_suffix(".part")
    arc.parent.mkdir(parents=True, exist_ok=True)
    with urllib.request.urlopen(url, timeout=60) as r, open(part, "wb") as f:
        limit = v["archive"]["size"] + 1
        data = r.read(limit)
        if len(data) >= limit:
            part.unlink(missing_ok=True)
            raise SystemExit("download larger than the recorded size")
        f.write(data)
    if sha256(part) != v["archive"]["sha256"]:
        part.unlink()
        raise SystemExit("downloaded archive SHA-256 mismatch; discarded")
    part.rename(arc)
    print(f"{arc.relative_to(ROOT)}: downloaded and verified")
    return 0


def cmd_set_url(a):
    if not a.url.startswith("https://"):
        raise SystemExit("the archive URL must be HTTPS")
    cat = load_catalog()
    _, v = find_version(cat, a.ref)
    v["archive"]["url"] = a.url
    save_catalog(cat)
    print(f"{a.ref}: url recorded")
    return 0


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = p.add_subparsers(dest="cmd", required=True)
    add = s.add_parser("add")
    add.add_argument("name"); add.add_argument("version"); add.add_argument("archive")
    add.add_argument("--kind", required=True, choices=KINDS)
    add.add_argument("--title"); add.add_argument("--source")
    add.add_argument("--requires", nargs="*", default=[])
    s.add_parser("check"); s.add_parser("render")
    f = s.add_parser("fetch"); f.add_argument("ref")
    u = s.add_parser("set-url"); u.add_argument("ref"); u.add_argument("url")
    a = p.parse_args()
    return {"add": cmd_add, "check": cmd_check, "render": cmd_render, "fetch": cmd_fetch,
            "set-url": cmd_set_url}[a.cmd](a) or 0


if __name__ == "__main__":
    sys.exit(main())
