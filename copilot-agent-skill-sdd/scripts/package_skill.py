#!/usr/bin/env python3
"""
検証済みのSkillディレクトリをZIP化する。

Agent Builder / Copilot Studio にアップロードするパッケージを作成する前に、
scripts/validate_skill.py で合格していることを確認してから実行すること。

Usage:
    python scripts/package_skill.py <skill-directory> [--version 1.0]
"""

import argparse
import sys
import zipfile
from pathlib import Path

EXCLUDE_NAMES = {".DS_Store", "__pycache__", ".git"}
EXCLUDE_SUFFIXES = {".pyc"}


def should_exclude(path: Path) -> bool:
    if path.name in EXCLUDE_NAMES:
        return True
    if path.suffix in EXCLUDE_SUFFIXES:
        return True
    return False


def package(skill_dir: Path, version: str) -> Path:
    skill_name = skill_dir.name
    out_path = skill_dir.parent / f"{skill_name}-v{version}.zip"

    with zipfile.ZipFile(out_path, "w", zipfile.ZIP_DEFLATED) as zf:
        for path in sorted(skill_dir.rglob("*")):
            if path.is_dir():
                continue
            if should_exclude(path):
                continue
            arcname = Path(skill_name) / path.relative_to(skill_dir)
            zf.write(path, arcname)

    return out_path


def main() -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")

    parser = argparse.ArgumentParser()
    parser.add_argument("skill_dir", type=str)
    parser.add_argument("--version", type=str, default="1.0")
    args = parser.parse_args()

    skill_dir = Path(args.skill_dir).resolve()
    if not (skill_dir / "SKILL.md").exists():
        print(f"ERROR: {skill_dir} に SKILL.md が見つかりません")
        return 1

    out_path = package(skill_dir, args.version)
    size_mb = out_path.stat().st_size / 1024 / 1024

    print(f"作成完了: {out_path}")
    print(f"サイズ: {size_mb:.2f}MB")

    if size_mb > 50:
        print("警告: 50MBのAgent Builder上限を超えています")
        return 1

    print()
    print("次のステップ:")
    print("  Agent Builder: Build タブ > Skills > Add skill > Upload")
    print("  Copilot Studio: Build タブ > Skills > パッケージをアップロード")

    return 0


if __name__ == "__main__":
    sys.exit(main())
