#!/usr/bin/env python3
"""
Agent Skill / Agent Builder 制約チェッカー。

agentskills.io のSKILL.md仕様と、Microsoft 365 Copilot Agent Builderの
技術制約(文字数・ファイルサイズ・ディレクトリ階層・Skill数)を検証する。

Usage:
    python scripts/validate_skill.py <skill-directory>

Exit code:
    0 = 全チェック合格
    1 = 1つ以上の違反あり
"""

import re
import sys
from pathlib import Path

NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
MAX_NAME_LEN = 64
MAX_DESC_LEN = 1024
MAX_COMPAT_LEN = 500
MAX_SKILL_MD_CHARS = 20000       # Agent Builder制約(20,000文字)
MAX_SKILL_MD_LINES = 500          # agentskills.io推奨
MAX_PACKAGE_BYTES = 50 * 1024 * 1024   # 50MB
MAX_FILE_BYTES = 25 * 1024 * 1024      # 25MB
MAX_DIR_DEPTH = 3


class Result:
    def __init__(self):
        self.errors: list[str] = []
        self.warnings: list[str] = []

    def error(self, msg: str) -> None:
        self.errors.append(msg)

    def warn(self, msg: str) -> None:
        self.warnings.append(msg)

    @property
    def ok(self) -> bool:
        return not self.errors


def parse_frontmatter(text: str) -> tuple[dict, str]:
    """ごく単純なYAMLフロントマター解析(外部依存を避けるための簡易実装)。"""
    if not text.startswith("---"):
        return {}, text
    parts = text.split("---", 2)
    if len(parts) < 3:
        return {}, text
    raw_fm, body = parts[1], parts[2]
    fm: dict = {}
    key = None
    for line in raw_fm.splitlines():
        if not line.strip():
            continue
        if line.startswith(" ") or line.startswith("\t"):
            # metadataのネストした値などはざっくり文字列として連結
            if key:
                fm[key] = (fm.get(key, "") + " " + line.strip()).strip()
            continue
        if ":" in line:
            k, _, v = line.partition(":")
            key = k.strip()
            fm[key] = v.strip().strip('"').strip("'")
    return fm, body


def check_frontmatter(fm: dict, dir_name: str, result: Result) -> None:
    name = fm.get("name", "")
    description = fm.get("description", "")

    if not name:
        result.error("frontmatter: `name` が存在しません(必須)")
    else:
        if len(name) > MAX_NAME_LEN:
            result.error(f"name: {len(name)}文字 (最大{MAX_NAME_LEN}文字)")
        if not NAME_RE.match(name):
            result.error(
                "name: 小文字英数字とハイフンのみ、先頭末尾ハイフン禁止、"
                "連続ハイフン禁止の規則に違反しています"
            )
        if name != dir_name:
            result.error(
                f"name: `{name}` が親ディレクトリ名 `{dir_name}` と一致していません"
            )

    if not description:
        result.error("frontmatter: `description` が存在しません(必須)")
    else:
        if len(description) > MAX_DESC_LEN:
            result.error(f"description: {len(description)}文字 (最大{MAX_DESC_LEN}文字)")
        if len(description) < 20:
            result.warn("description: 短すぎる可能性があります。何をするか+いつ使うかを明記してください")

    compat = fm.get("compatibility", "")
    if compat and len(compat) > MAX_COMPAT_LEN:
        result.error(f"compatibility: {len(compat)}文字 (最大{MAX_COMPAT_LEN}文字)")


def check_skill_md_body(skill_md_path: Path, result: Result) -> None:
    text = skill_md_path.read_text(encoding="utf-8")
    char_count = len(text)
    line_count = text.count("\n") + 1

    if char_count > MAX_SKILL_MD_CHARS:
        result.error(
            f"SKILL.md: {char_count}文字 (Agent Builder上限{MAX_SKILL_MD_CHARS}文字を超過)"
        )
    if line_count > MAX_SKILL_MD_LINES:
        result.warn(
            f"SKILL.md: {line_count}行 (推奨上限{MAX_SKILL_MD_LINES}行を超過。"
            "references/への分割を検討してください)"
        )


def check_directory_structure(skill_dir: Path, result: Result) -> None:
    max_depth_found = 0
    total_size = 0
    for path in skill_dir.rglob("*"):
        if path.is_file():
            rel = path.relative_to(skill_dir)
            depth = len(rel.parts)
            max_depth_found = max(max_depth_found, depth)
            size = path.stat().st_size
            total_size += size
            if size > MAX_FILE_BYTES:
                result.error(
                    f"ファイルサイズ超過: {rel} ({size / 1024 / 1024:.1f}MB, "
                    f"上限{MAX_FILE_BYTES / 1024 / 1024:.0f}MB)"
                )

    if max_depth_found > MAX_DIR_DEPTH:
        result.error(
            f"ディレクトリ階層: {max_depth_found}階層 (上限{MAX_DIR_DEPTH}階層を超過)"
        )

    if total_size > MAX_PACKAGE_BYTES:
        result.error(
            f"パッケージ合計サイズ超過: {total_size / 1024 / 1024:.1f}MB "
            f"(上限{MAX_PACKAGE_BYTES / 1024 / 1024:.0f}MB)"
        )
    else:
        result.warn(f"パッケージ合計サイズ: {total_size / 1024 / 1024:.2f}MB")


def check_file_references(skill_md_path: Path, skill_dir: Path, result: Result) -> None:
    """SKILL.md本文中の相対パスリンクが実在するか確認する(簡易チェック)。"""
    text = skill_md_path.read_text(encoding="utf-8")
    for match in re.finditer(r"\]\(([^)]+\.md)\)", text):
        rel_path = match.group(1)
        if rel_path.startswith("http"):
            continue
        target = (skill_dir / rel_path).resolve()
        if not target.exists():
            result.error(f"リンク先が存在しません: {rel_path}")


def main() -> int:
    # Windows(cp932コンソール)でも日本語・記号を安全に出力する
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")

    if len(sys.argv) != 2:
        print("Usage: python scripts/validate_skill.py <skill-directory>")
        return 1

    skill_dir = Path(sys.argv[1]).resolve()
    skill_md_path = skill_dir / "SKILL.md"

    if not skill_md_path.exists():
        print(f"ERROR: {skill_md_path} が見つかりません")
        return 1

    result = Result()
    text = skill_md_path.read_text(encoding="utf-8")
    fm, _ = parse_frontmatter(text)

    check_frontmatter(fm, skill_dir.name, result)
    check_skill_md_body(skill_md_path, result)
    check_directory_structure(skill_dir, result)
    check_file_references(skill_md_path, skill_dir, result)

    print(f"検証対象: {skill_dir}")
    print()

    if result.errors:
        print(f"✗ {len(result.errors)}件のエラー:")
        for e in result.errors:
            print(f"  - {e}")
    else:
        print("✓ エラーなし")

    if result.warnings:
        print()
        print(f"⚠ {len(result.warnings)}件の警告:")
        for w in result.warnings:
            print(f"  - {w}")

    print()
    print("合格" if result.ok else "不合格: 上記エラーを修正してください")

    return 0 if result.ok else 1


if __name__ == "__main__":
    sys.exit(main())
