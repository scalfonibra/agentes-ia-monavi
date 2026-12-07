#!/usr/bin/env python3
"""Install Plugin DellOS v2 files into a Claude Code project."""

from __future__ import annotations

import filecmp
import json
import shutil
import subprocess
import sys
from pathlib import Path


def copy_file(src: Path, dst: Path, copied: list[str], skipped: list[str]) -> None:
    dst.parent.mkdir(parents=True, exist_ok=True)
    if dst.exists():
        if filecmp.cmp(src, dst, shallow=False):
            skipped.append(str(dst))
            return
        alt = dst.with_name(dst.stem + ".plugin-v2" + dst.suffix)
        shutil.copy2(src, alt)
        copied.append(str(alt))
        return
    shutil.copy2(src, dst)
    copied.append(str(dst))


def copy_tree_contents(src_dir: Path, dst_dir: Path, copied: list[str], skipped: list[str]) -> None:
    for src in sorted(src_dir.rglob("*")):
        if src.is_dir():
            continue
        if "__pycache__" in src.parts or src.suffix == ".pyc":
            continue
        rel = src.relative_to(src_dir)
        copy_file(src, dst_dir / rel, copied, skipped)


def main() -> int:
    if len(sys.argv) != 2:
        print("Uso: python3 instalar-standalone.py /caminho/do/projeto", file=sys.stderr)
        return 2

    package_root = Path(__file__).resolve().parents[1]
    target = Path(sys.argv[1]).expanduser().resolve()
    target.mkdir(parents=True, exist_ok=True)

    copied: list[str] = []
    skipped: list[str] = []

    copy_file(package_root / "templates/CLAUDE.md", target / "CLAUDE.md", copied, skipped)
    copy_file(package_root / "templates/settings.json", target / ".claude/settings.json", copied, skipped)
    copy_tree_contents(package_root / "output-styles", target / ".claude/output-styles", copied, skipped)
    copy_tree_contents(package_root / "agents", target / ".claude/agents", copied, skipped)
    copy_tree_contents(package_root / "skills", target / ".claude/skills", copied, skipped)
    copy_tree_contents(package_root / "templates/rules", target / ".claude/rules", copied, skipped)
    copy_tree_contents(package_root / "templates/memory", target / ".claude/memory", copied, skipped)
    copy_tree_contents(package_root / "bin", target / ".claude/bin", copied, skipped)

    bootstrap = package_root / "bin/dellos-bootstrap.py"
    result = subprocess.run([sys.executable, str(bootstrap), str(target)], check=False, text=True, capture_output=True)

    output = {
        "target": str(target),
        "copied_or_examples": copied,
        "skipped_existing": skipped,
        "bootstrap_returncode": result.returncode,
        "bootstrap_stdout": result.stdout,
        "bootstrap_stderr": result.stderr,
    }
    print(json.dumps(output, indent=2, ensure_ascii=False))
    return result.returncode


if __name__ == "__main__":
    raise SystemExit(main())
