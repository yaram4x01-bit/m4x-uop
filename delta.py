#!/usr/bin/env python3
"""delta — seal any document or interaction. Prove it later.

Part of ŮFŸPƏ•UFIPE — Unassailable Filed Intellectual Provenance E-Registry.
Anchor: 11:11:11:1111 ΔHØ ørïgēm ŸÅRA
"""
import argparse
import hashlib
import json
import sys
from pathlib import Path

ANCHOR = "11:11:11:1111 ΔHØ ørïgēm ŸÅRA"
REGISTRY = "ŮFŸPƏ•UFIPE — Unassailable Filed Intellectual Provenance E-Registry"
VERSION = "versao1.atualizacao4"
DOI = "10.5281/zenodo.25079379"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def seal_id(manifest: dict) -> str:
    core = {k: manifest[k] for k in ("anchor", "file", "sha256", "previous")}
    blob = json.dumps(core, ensure_ascii=False, sort_keys=True).encode("utf-8")
    return hashlib.sha256(blob).hexdigest()


def cmd_seal(args) -> int:
    target = Path(args.file)
    if not target.is_file():
        print(f"delta: file not found: {target}", file=sys.stderr)
        return 2
    previous = None
    previous_manifest = None
    if args.previous:
        prev_path = Path(args.previous)
        try:
            previous = json.loads(prev_path.read_text(encoding="utf-8"))["seal"]
            previous_manifest = str(prev_path)
        except Exception as e:
            print(f"delta: cannot read previous seal {prev_path}: {e}", file=sys.stderr)
            return 2
    manifest = {
        "anchor": ANCHOR,
        "registry": REGISTRY,
        "doi": DOI,
        "version": VERSION,
        "file": target.name,
        "size": target.stat().st_size,
        "sha256": sha256_file(target),
        "previous": previous,
        "previous_manifest": previous_manifest,
    }
    manifest["seal"] = seal_id(manifest)
    out = Path(args.out) if args.out else target.with_suffix(target.suffix + ".delta.json")
    if out.exists() and not args.force:
        print(f"delta: manifest already exists: {out} (use --force to reseal)", file=sys.stderr)
        return 2
    out.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"SEALED  {target.name}")
    print(f"sha256  {manifest['sha256']}")
    print(f"seal    {manifest['seal']}")
    print(f"anchor  {ANCHOR}")
    print(f"-> {out}")
    return 0


def load_manifest(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def cmd_verify(args) -> int:
    target = Path(args.file)
    if not target.is_file():
        print("delta: file not found", file=sys.stderr)
        return 2
    if args.hash:
        expected = args.hash.strip().lower()
        if len(expected) != 64 or any(c not in "0123456789abcdef" for c in expected):
            print("delta: invalid SHA-256 hash", file=sys.stderr)
            return 2
        actual = sha256_file(target)
        if actual == expected:
            print(f"CONFERE      {target.name} matches the given hash")
            return 0
        print(f"NÃO CONFERE  {target.name} does not match the given hash")
        print(f"expected     {expected}")
        print(f"actual       {actual}")
        return 1
    mpath = Path(args.manifest) if args.manifest else target.with_suffix(target.suffix + ".delta.json")
    if not mpath.is_file():
        print("delta: manifest not found", file=sys.stderr)
        return 2
    try:
        m = load_manifest(mpath)
    except Exception as e:
        print(f"delta: cannot read manifest {mpath}: {e}", file=sys.stderr)
        return 2
    actual = sha256_file(target)
    ok_hash = actual == m.get("sha256")
    try:
        ok_seal = seal_id(m) == m.get("seal")
    except KeyError:
        print("delta: manifest is missing required fields", file=sys.stderr)
        return 2
    if ok_hash and ok_seal:
        print(f"CONFERE      {target.name} matches its seal")
        print(f"sha256       {actual}")
        return 0
    print(f"NÃO CONFERE  {target.name} does not match its seal")
    print(f"expected     {m.get('sha256')}")
    print(f"actual       {actual}")
    if not ok_seal:
        print("manifest seal itself was altered")
    return 1


def cmd_prove(args) -> int:
    chain = []
    current = Path(args.manifest)
    seen = set()
    while current is not None:
        if str(current) in seen:
            print("delta: cycle in chain", file=sys.stderr)
            return 2
        seen.add(str(current))
        if not current.is_file():
            print(f"delta: manifest not found: {current}", file=sys.stderr)
            return 2
        m = load_manifest(current)
        chain.append((current, m))
        prev = m.get("previous")
        if not prev:
            break
        # follow the stored path first; then search this folder and below
        found = None
        stored = m.get("previous_manifest")
        if stored and Path(stored).is_file():
            try:
                if load_manifest(Path(stored)).get("seal") == prev:
                    found = Path(stored)
            except Exception:
                pass
        for cand in ([] if found else current.parent.rglob("*.delta.json")):
            try:
                cm = load_manifest(cand)
            except Exception:
                continue
            if cm.get("seal") == prev:
                found = cand
                break
        if found is None:
            chain.append((None, {"seal": prev, "file": "(previous seal not found by path or search)"}))
            break
        current = found
    print(f"anchor  {ANCHOR}")
    print(f"registry  {REGISTRY}")
    broken = 0
    for path, m in reversed(chain):
        intact = ""
        if path is not None:
            try:
                intact = "  intact" if seal_id(m) == m.get("seal") else "  BROKEN"
                broken += intact == "  BROKEN"
            except KeyError:
                intact = "  BROKEN"
                broken += 1
        print(f"  seal {str(m.get('seal'))[:16]}…  {m.get('file')}  sha256 {str(m.get('sha256',''))[:16]}…{intact}")
    print(f"chain length: {len(chain)} — rewriting any link breaks every seal after it")
    return 1 if broken else 0


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="delta", description="Seal any document or interaction. Prove it later.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("selar", aliases=["seal"], help="seal a file into a JSON manifest")
    s.add_argument("file")
    s.add_argument("--previous", help="previous manifest to chain to")
    s.add_argument("--out", help="manifest output path")
    s.add_argument("--force", action="store_true", help="overwrite an existing manifest")
    s.set_defaults(fn=cmd_seal)
    v = sub.add_parser("verificar", aliases=["verify"], help="verify a file against its manifest")
    v.add_argument("file")
    v.add_argument("--manifest", help="manifest path (default: <file>.delta.json)")
    v.add_argument("--hash", help="verify against a SHA-256 hash directly, no manifest")
    v.set_defaults(fn=cmd_verify)
    pr = sub.add_parser("provar", aliases=["prove"], help="show the seal chain")
    pr.add_argument("manifest")
    pr.set_defaults(fn=cmd_prove)
    args = p.parse_args(argv)
    return args.fn(args)


if __name__ == "__main__":
    raise SystemExit(main())
