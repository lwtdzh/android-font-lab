#!/usr/bin/env python3
"""Enforce the public repository's source-only and no-credentials policy."""

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FONT_SUFFIXES = {".ttf", ".otf", ".ttc", ".otc", ".woff", ".woff2", ".itz"}
SECRET_PATTERNS = [
    re.compile(r"gh[pousr]_[A-Za-z0-9]{20,}"),
    re.compile(r"github_pat_[A-Za-z0-9_]+"),
    re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
]


def public_files():
    for path in ROOT.rglob("*"):
        if not path.is_file():
            continue
        relative = path.relative_to(ROOT)
        if any(part in {".git", ".venv", ".tools", "build", "__pycache__"} for part in relative.parts):
            continue
        if relative.parts[0] == "artifacts" and relative.name not in {"README.md", "SHA256SUMS.txt"}:
            continue
        yield relative


def main():
    errors = []
    for relative in public_files():
        path = ROOT / relative
        if relative.suffix.lower() in FONT_SUFFIXES:
            errors.append(f"Font/package binary is not permitted in public history: {relative}")
        if relative.parts[0] == ".itz-preview":
            errors.append(f"Local build material should not be committed: {relative}")
        if relative.suffix not in {".md", ".py", ".txt", ".yml", ".yaml", ".gitignore"} and relative.name != "LICENSE":
            continue
        text = path.read_text(encoding="utf-8")
        for pattern in SECRET_PATTERNS:
            if pattern.search(text):
                errors.append(f"Potential credential: {relative}")
        if path.suffix == ".md":
            for target in re.findall(r"\]\(([^)]+)\)", text):
                target = target.split("#", 1)[0]
                if not target or re.match(r"^(?:https?://|mailto:)", target):
                    continue
                if not (path.parent / target).exists():
                    errors.append(f"Broken local Markdown link in {relative}: {target}")
    if errors:
        print("\n".join(errors))
        return 1
    print("PASS: no proprietary font binaries or credentials; local Markdown links resolve.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

