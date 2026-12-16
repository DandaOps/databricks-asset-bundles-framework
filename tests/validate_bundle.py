"""Validate a rendered bundle (databricks.yml + includes) against the official bundle JSON schema.

usage: python validate_bundle.py <schema.json> <bundle_dir>
The schema comes from `databricks bundle schema`. It uses \\p{..} regex classes, so the
`regex` module replaces `re` inside jsonschema.
"""
import glob
import json
import os
import sys

import jsonschema
import jsonschema._keywords as keywords
import regex
import yaml

keywords.re = regex


def load_bundle(root: str) -> dict:
    with open(os.path.join(root, "databricks.yml")) as fh:
        doc = yaml.safe_load(fh)
    for pattern in doc.get("include", []):
        for path in sorted(glob.glob(os.path.join(root, pattern))):
            with open(path) as fh:
                part = yaml.safe_load(fh) or {}
            for kind, items in part.get("resources", {}).items():
                doc.setdefault("resources", {}).setdefault(kind, {}).update(items)
    return doc


def main() -> int:
    with open(sys.argv[1]) as fh:
        schema = json.load(fh)
    root = sys.argv[2]
    errors = sorted(jsonschema.Draft7Validator(schema).iter_errors(load_bundle(root)), key=lambda e: list(e.path))
    for e in errors[:20]:
        print("ERR", "/".join(map(str, e.path)), "-", e.message[:200])
    print(f"{root}: {len(errors)} schema errors")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
