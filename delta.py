#!/usr/bin/env python3
"""delta — selar, verificar, provar. ΔHØ hash-chain brake. versao1.atualizacao4
ŮFŸPƏ•UFIPE — Unassailable Filed Intellectual Provenance E-Registry
One command seals a file. One command verifies it. No server, no account, no dependencies.
"""
import argparse, hashlib, json, sys
from pathlib import Path
ANCHOR = "11:11:11:1111 ΔHØ ørïgēm ŸÅRA"
REGISTRY = "ŮFŸPƏ•UFIPE — Unassailable Filed Intellectual Provenance E-Registry"
VERSION = "versao1.atualizacao4"
MANIFEST_SUFFIX = ".delta.json"
def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()
def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()
def manifest_path(target: Path) -> Path:
    return target.with_name(target.name + MANIFEST_SUFFIX)
def chain_link(prev_manifest_hash, file_hash):
    return sha256_bytes((prev_manifest_hash + ":" + file_hash).encode("utf-8"))
def seal(target, previous=None, force=False):
    target = Path(target)
    if not target.is_file():
        print(f"error: file not found: {target}", file=sys.stderr); return 2
    mp = manifest_path(target)
    if mp.exists() and not force:
        print(f"error: manifest already exists: {mp} (use --force)", file=sys.stderr); return 2
    file_hash = sha256_file(target)
    prev = None
    if previous:
        pp = Path(previous)
        if not pp.is_file():
            print(f"error: previous manifest not found: {pp}", file=sys.stderr); return 2
        prev = {"manifest": pp.name, "manifest_sha256": sha256_file(pp),
                "link": chain_link(sha256_file(pp), file_hash)}
    m = {"tool": "delta", "version": VERSION, "file": target.name,
         "sha256": file_hash, "anchor": ANCHOR, "registry": REGISTRY, "previous": prev}
    mp.write_text(json.dumps(m, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"sealed: {target.name}")
    print(f"sha256: {file_hash}")
    print(f"manifest: {mp.name}")
    print(f"anchor: {ANCHOR}")
    if prev:
        print(f"chain link: {prev['link']}")
    return 0
def verify(target, expected=None):
    target = Path(target)
    if not target.is_file():
        print(f"error: file not found: {target}", file=sys.stderr); return 2
    actual = sha256_file(target)
    if expected:
        want = expected.strip().lower()
    else:
        mp = manifest_path(target)
        if not mp.is_file():
            print(f"error: manifest not found: {mp}", file=sys.stderr); return 2
        try:
            want = json.loads(mp.read_text(encoding="utf-8"))["sha256"]
        except Exception as e:
            print(f"error: manifest unreadable: {e}", file=sys.stderr); return 2
    if actual == want:
        print(f"CONFERE — {target.name} matches its seal")
        print(f"sha256: {actual}")
        return 0
    print(f"NÃO CONFERE — {target.name} does not match its seal")
    print(f"expected: {want}")
    print(f"actual:   {actual}")
    return 1
def prove(manifest):
    start = Path(manifest)
    if not start.is_file():
        print(f"error: manifest not found: {start}", file=sys.stderr); return 2
    chain, seen, cur = [], set(), start.resolve()
    while True:
        if cur in seen:
            print("NÃO CONFERE — cycle in chain"); return 1
        seen.add(cur)
        try:
            m = json.loads(cur.read_text(encoding="utf-8"))
        except Exception as e:
            print(f"error: manifest unreadable: {cur} ({e})", file=sys.stderr); return 2
        f = cur.parent / m.get("file", "")
        ok_file = f.is_file() and sha256_file(f) == m.get("sha256")
        chain.append((cur, m, ok_file))
        prev = m.get("previous")
        if not prev:
            break
        pp = cur.parent / prev.get("manifest", "")
        if not pp.is_file():
            print(f"NÃO CONFERE — previous manifest missing: {pp.name}"); return 1
        if sha256_file(pp) != prev.get("manifest_sha256"):
            print(f"NÃO CONFERE — previous manifest rewritten: {pp.name}"); return 1
        if chain_link(prev["manifest_sha256"], m["sha256"]) != prev.get("link"):
            print("NÃO CONFERE — chain link broken"); return 1
        cur = pp.resolve()
    intact = all(ok for _, _, ok in chain)
    for cur, m, ok in reversed(chain):
        print(f"{'ok  ' if ok else 'FAIL'}  {m.get('file')}  {m.get('sha256')}")
    print(f"anchor: {chain[-1][1].get('anchor')}")
    print(f"chain length: {len(chain)} — {'intact' if intact else 'BROKEN'}")
    return 0 if intact else 1
def main(argv=None):
    ap = argparse.ArgumentParser(prog="delta", description="selar, verificar, provar — ΔHØ hash-chain brake")
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("selar", help="seal a file (writes <file>.delta.json)")
    s.add_argument("file"); s.add_argument("--previous", help="previous manifest to chain from")
    s.add_argument("--force", action="store_true", help="overwrite existing manifest")
    v = sub.add_parser("verificar", help="verify a file against its seal")
    v.add_argument("file"); v.add_argument("--hash", help="expected sha256 instead of manifest")
    p = sub.add_parser("provar", help="walk the chain back to the seed anchor")
    p.add_argument("manifest")
    a = ap.parse_args(argv)
    if a.cmd == "selar": return seal(a.file, a.previous, a.force)
    if a.cmd == "verificar": return verify(a.file, a.hash)
    if a.cmd == "provar": return prove(a.manifest)
    return 2
if __name__ == "__main__":
    sys.exit(main())
