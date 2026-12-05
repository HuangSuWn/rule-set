#!/usr/bin/env python3
"""Validate generated sing-box JSON and SRS rule-set artifacts."""

import argparse
import json
import sys
from pathlib import Path


def verify(output_dir: Path) -> int:
    if not output_dir.is_dir():
        print(f"ERROR: output directory does not exist: {output_dir}", file=sys.stderr)
        return 1

    artifacts = sorted(
        path for path in output_dir.iterdir()
        if path.is_file() and path.suffix in {".json", ".srs"}
    )
    json_files = [path for path in artifacts if path.suffix == ".json"]
    srs_files = [path for path in artifacts if path.suffix == ".srs"]

    if not artifacts:
        print("ERROR: no sing-box rule-set artifacts were generated", file=sys.stderr)
        return 1

    errors = []
    for path in json_files:
        try:
            with path.open("r", encoding="utf-8") as handle:
                data = json.load(handle)
            if not isinstance(data, dict):
                raise ValueError("top-level JSON value must be an object")
            if data.get("version") != 4:
                raise ValueError("expected rule-set version 4")
            if not isinstance(data.get("rules"), list):
                raise ValueError("expected a rules array")
            compiled = path.with_suffix(".srs")
            if not compiled.is_file() or compiled.stat().st_size == 0:
                raise ValueError(f"compiled SRS is missing or empty: {compiled.name}")
        except Exception as exc:
            errors.append(f"{path.name}: {exc}")

    for path in srs_files:
        if path.stat().st_size == 0:
            errors.append(f"{path.name}: SRS file is empty")

    if errors:
        for error in errors:
            print(f"ERROR: {error}", file=sys.stderr)
        return 1

    print(
        f"Verified {len(json_files)} JSON and {len(srs_files)} SRS "
        f"artifacts in {output_dir}"
    )
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("rule/singbox"),
        help="directory containing generated sing-box artifacts",
    )
    args = parser.parse_args()
    return verify(args.output_dir)


if __name__ == "__main__":
    raise SystemExit(main())
