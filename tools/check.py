#!/usr/bin/env python3
"""Checks every record without a network.

auditmatch decides whether one record is well written, so that the rules live in
one place. This script adds what needs more than one file: names and duplicates.

Usage: python3 tools/check.py [path to auditmatch]
"""
import json
import pathlib
import re
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
NAME = re.compile(r"[a-z0-9]+(-[a-z0-9]+)*--[a-z0-9]+(-[a-z0-9]+)*\.json")
# Nothing answers here, so auditmatch checks the format and then says "unknown".
NOWHERE = "http://127.0.0.1:9"


def problems_with(files, networks):
    """Yields one line for each problem. `networks` maps a file to its folder."""
    seen = {}
    for path in files:
        if not NAME.fullmatch(path.name):
            yield f"{path.name}: the name must look like project-contract--auditor.json"
        try:
            record = json.loads(path.read_text())
        except ValueError as error:
            yield f"{path.name}: this is not JSON ({error})"
            continue
        if record.get("network") != networks[path]:
            yield f"{path.name}: a record for {record.get('network')} cannot be in the folder {networks[path]}"
        key = (record.get("contract_id"), record.get("report_url"))
        if key in seen:
            yield f"{path.name}: the same contract and report are already in {seen[key]}"
        seen[key] = path.name


def well_written(tool, path):
    """Asks auditmatch. It prints JSON only if it could read the record."""
    run = subprocess.run([tool, "check", "--json", "--rpc-url", NOWHERE, str(path)], capture_output=True, text=True)
    return bool(run.stdout.strip()), run.stderr.strip()


def main():
    tool = sys.argv[1] if len(sys.argv) > 1 else "auditmatch"
    files = sorted((ROOT / "records").glob("*/*"))
    found = list(problems_with(files, {path: path.parent.name for path in files}))
    try:
        for path in files + [ROOT / "examples" / "valid.json"]:
            good, message = well_written(tool, path)
            if not good:
                found.append(message)
        if well_written(tool, ROOT / "examples" / "invalid.json")[0]:
            found.append("examples/invalid.json was accepted, so this check cannot be trusted")
    except FileNotFoundError:
        sys.exit(f"Cannot find {tool}. CONTRIBUTING.md explains how to build it.")
    if found or not files:
        sys.exit("\n".join(found or ["There are no records."]))
    known = sum(1 for path in files if json.loads(path.read_text())["audited_wasm_hash"])
    print(f"{len(files)} records are well written. {known} say which code was audited; {len(files) - known} are still unknown.")


if __name__ == "__main__":
    main()
