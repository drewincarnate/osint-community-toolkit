"""Offline evidence manifests for public-interest research. Python 3.10+."""
import argparse
import hashlib
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit

SCHEMA = 1
STATUSES = ("source", "official-claim", "analysis", "unresolved")
HEX = re.compile(r"^[0-9a-f]{64}$")


def public_url(value):
    """Basic URL hygiene only; does not certify that a resource is public."""
    try:
        u = urlsplit(value)
        if u.scheme not in ("http", "https") or not u.hostname or u.username or u.password:
            raise ValueError
        if u.query or u.fragment:
            raise ValueError
        if any(c.isspace() for c in value):
            raise ValueError
    except ValueError:
        raise ValueError("Use a clean HTTP(S) citation URL without credentials, query or fragment.") from None
    return value


def digest(path):
    with Path(path).open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest() if hasattr(hashlib, "file_digest") else _digest(handle)


def _digest(handle):
    h = hashlib.sha256()
    for chunk in iter(lambda: handle.read(1024 * 1024), b""):
        h.update(chunk)
    return h.hexdigest()


def make_record(file, source, title, status="source", observed=None, note=""):
    source = public_url(source)
    if status not in STATUSES or not title.strip():
        raise ValueError("A title and valid evidence status are required.")
    observed = observed or datetime.now(timezone.utc).isoformat(timespec="seconds")
    date = datetime.fromisoformat(observed.replace("Z", "+00:00"))
    if date.tzinfo is None:
        raise ValueError("Observation time needs an explicit timezone.")
    return {"schema": SCHEMA, "source": source, "title": title.strip(),
            "observed_at": date.astimezone(timezone.utc).isoformat(timespec="seconds"),
            "status": status, "sha256": digest(file), "bytes": Path(file).stat().st_size,
            "note": note}


def read_manifest(path):
    record = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(record, dict) or record.get("schema") != SCHEMA:
        raise ValueError("Unsupported manifest schema.")
    required = {"source", "title", "observed_at", "status", "sha256", "bytes", "note"}
    if not required <= record.keys():
        raise ValueError("Incomplete manifest.")
    if not isinstance(record["sha256"], str) or not HEX.fullmatch(record["sha256"]):
        raise ValueError("Invalid SHA-256.")
    if not isinstance(record["bytes"], int) or record["bytes"] < 0:
        raise ValueError("Invalid file length.")
    if not all(isinstance(record[key], str) for key in ("source", "title", "observed_at", "status", "note")):
        raise ValueError("Invalid text field.")
    public_url(record["source"])
    if record["status"] not in STATUSES or not record["title"].strip():
        raise ValueError("Invalid status or empty title.")
    if datetime.fromisoformat(record["observed_at"].replace("Z", "+00:00")).tzinfo is None:
        raise ValueError("Invalid observation timestamp.")
    return record


def compare(old, new):
    if old["source"] != new["source"]:
        raise ValueError("Compare snapshots from the same canonical source URL.")
    changed = old["sha256"] != new["sha256"]
    return {"source": old["source"], "content_changed": changed,
            "old_observed_at": old["observed_at"], "new_observed_at": new["observed_at"],
            "old_sha256": old["sha256"], "new_sha256": new["sha256"],
            "old_bytes": old["bytes"], "new_bytes": new["bytes"],
            "interpretation": "File bytes differ; inspect and contextualize." if changed else "File bytes match; this does not establish that every underlying fact is unchanged."}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest="command", required=True)
    add = sub.add_parser("capture", help="Create a local evidence manifest; no network requests.")
    add.add_argument("file")
    add.add_argument("--source", required=True)
    add.add_argument("--title", required=True)
    add.add_argument("--status", choices=STATUSES, default="source")
    add.add_argument("--observed")
    add.add_argument("--note", default="")
    add.add_argument("--output", required=True)
    check = sub.add_parser("verify", help="Compare local file bytes against a manifest.")
    check.add_argument("file")
    check.add_argument("manifest")
    diff = sub.add_parser("compare", help="Compare two manifests for the same source.")
    diff.add_argument("old")
    diff.add_argument("new")
    args = ap.parse_args(argv)
    try:
        if args.command == "capture":
            rec = make_record(args.file, args.source, args.title, args.status, args.observed, args.note)
            # Exclusive creation avoids accidentally replacing prior observations.
            with Path(args.output).open("x", encoding="utf-8") as handle:
                json.dump(rec, handle, indent=2)
                handle.write("\n")
            print(f"Saved manifest: {args.output}")
        elif args.command == "verify":
            rec = read_manifest(args.manifest)
            matched = digest(args.file) == rec["sha256"] and Path(args.file).stat().st_size == rec["bytes"]
            print("MATCH" if matched else "MISMATCH")
            return 0 if matched else 1
        else:
            print(json.dumps(compare(read_manifest(args.old), read_manifest(args.new)), indent=2))
        return 0
    except (OSError, ValueError, TypeError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
