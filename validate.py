#!/usr/bin/env python3
"""Checklist validator for the dockerfile-templates pack.

Used because hadolint/Docker may not be installed. Checks per template:
  1. every FROM is pinned (explicit tag, not :latest / untagged)
  2. final USER is non-root (not root / 0, and present)
  3. HEALTHCHECK present
  4. multi-stage (>= 2 FROM) — warning only for single-stage templates
  5. .dockerignore present and non-empty
  6. README.md present
Exit code 0 = all hard checks pass.
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).parent
TEMPLATES = ["python-api", "node-api", "java-lavalink", "static-site"]


def check(name: str) -> tuple[list[str], list[str]]:
    folder = ROOT / name
    dockerfile = folder / "Dockerfile"
    errors, warnings = [], []
    if not dockerfile.exists():
        return [f"{name}: Dockerfile missing"], []
    text = dockerfile.read_text()
    lines = [l.strip() for l in text.splitlines()
             if l.strip() and not l.strip().startswith("#")]

    froms = [l for l in lines if l.upper().startswith("FROM ")]
    if not froms:
        errors.append("no FROM instruction")
    for f in froms:
        image = f.split()[1]
        if "@sha256:" in image:
            continue
        if ":" not in image.split("/")[-1]:
            errors.append(f"unpinned base image: {image}")
        elif image.rsplit(":", 1)[1] == "latest":
            errors.append(f"base image uses :latest: {image}")
    if len(froms) < 2:
        warnings.append("single-stage build (multi-stage preferred)")

    users = [l.split(None, 1)[1].strip() for l in lines
             if l.upper().startswith("USER ")]
    if not users:
        errors.append("no USER instruction (would run as root)")
    elif users[-1].split(":")[0] in ("root", "0"):
        errors.append(f"final USER is root: {users[-1]}")

    if not any(l.upper().startswith("HEALTHCHECK") for l in lines):
        errors.append("no HEALTHCHECK")

    ignore = folder / ".dockerignore"
    if not ignore.exists() or not ignore.read_text().strip():
        errors.append(".dockerignore missing or empty")
    if not (folder / "README.md").exists():
        errors.append("README.md missing")
    return errors, warnings


def main() -> int:
    failed = 0
    for name in TEMPLATES:
        errors, warnings = check(name)
        status = "FAIL" if errors else "PASS"
        if errors:
            failed += 1
        print(f"[{status}] {name}")
        for e in errors:
            print(f"       ERROR: {e}")
        for w in warnings:
            print(f"       warn:  {w}")
    print(f"\n{len(TEMPLATES) - failed}/{len(TEMPLATES)} templates passed "
          f"all hard checks.")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
