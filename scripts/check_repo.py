# -*- coding: utf-8 -*-
"""Check catalog vs disk, required docs, acknowledgement table, and local PII needles."""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "docs" / "catalog.json"
NEEDLES_FILE = ROOT / "docs" / "local" / "pii-needles.md"
TEXT_SUFFIX = {".md", ".txt", ".json", ".yml", ".yaml", ".html", ".xml"}
# 数据文件不参与自动扫描：爬取到的 CSV 天然含第三方论文作者名，会与词表大量重名。
# 代价是 CSV 里的个人数据（邮箱、账号）需人工过一眼，见 docs/ingest.md。
SKIP_SUFFIX = {".csv"}
# 参考文献类型标记：[J] [J/OL] [C] [M] [D] 等
REF_MARK = re.compile(r"\[[JCMD]")
SKIP_DIRS = {".git", ".venv", "venv", "node_modules", "site", "dist", "__pycache__"}


def course_dir_name(course: dict) -> str:
    # dir 用于「显示名与目录名不一致」的课程
    return course.get("dir") or f"{course['index']}.{course['name']}"


def load_needles() -> list[str]:
    if not NEEDLES_FILE.is_file():
        return []
    out = []
    for line in NEEDLES_FILE.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        out.append(line)
    return out


def iter_repo_files():
    for p in ROOT.rglob("*"):
        if not p.is_file():
            continue
        rel_parts = p.relative_to(ROOT).parts
        if any(part in SKIP_DIRS or part.startswith(".") for part in rel_parts):
            continue
        if rel_parts[:2] == ("docs", "local") and p.name != "README.md":
            continue
        yield p


def main() -> int:
    errors: list[str] = []
    warnings: list[str] = []

    required = [
        ROOT / "AGENTS.md",
        ROOT / "README.md",
        ROOT / "STATEMENT.md",
        ROOT / "docs" / "README.md",
        ROOT / "docs" / "conventions.md",
        ROOT / "docs" / "ingest.md",
        ROOT / "docs" / "pii.md",
        ROOT / "docs" / "maintenance.md",
        ROOT / "docs" / "catalog.json",
    ]
    for p in required:
        if not p.is_file():
            errors.append(f"missing {p.relative_to(ROOT)}")

    data = json.loads(CATALOG.read_text(encoding="utf-8"))
    catalog_dirs: set[Path] = set()

    for sem in data["semesters"]:
        sem_path = ROOT / sem["path"]
        if not sem_path.is_dir():
            errors.append(f"missing semester dir {sem['path']}")
            continue
        readme = sem_path / "README.md"
        if not readme.is_file():
            errors.append(f"missing {readme.relative_to(ROOT)}")
        for c in sem.get("courses") or []:
            cdir = sem_path / course_dir_name(c)
            catalog_dirs.add(cdir)
            if not cdir.is_dir():
                errors.append(f"catalog course missing on disk: {cdir.relative_to(ROOT)}")
                continue
            creadme = cdir / "README.md"
            if not creadme.is_file():
                errors.append(f"missing course README {creadme.relative_to(ROOT)}")
            else:
                text = creadme.read_text(encoding="utf-8")
                for heading in ("## 怎么学", "## 作业与实验清单", "## 本仓库有什么", "## 本仓库没有什么"):
                    if heading not in text:
                        errors.append(f"{creadme.relative_to(ROOT)} lacks `{heading}`")

    # disk courses not in catalog
    for sem in data["semesters"]:
        sem_path = ROOT / sem["path"]
        if not sem_path.is_dir():
            continue
        for child in sem_path.iterdir():
            if not child.is_dir():
                continue
            if child.name.startswith("."):
                continue
            if child not in catalog_dirs:
                warnings.append(f"on disk but not in catalog.json: {child.relative_to(ROOT)}")

    ack = (ROOT / "README.md").read_text(encoding="utf-8")
    if "| 人名 | 主要贡献 | 备注 |" not in ack:
        errors.append("root README 致谢表必须是三列：人名 | 主要贡献 | 备注")

    needles = load_needles()
    if not needles:
        warnings.append(
            f"no local PII needles at {NEEDLES_FILE.relative_to(ROOT)} (see docs/local/README.md)"
        )
    else:
        for p in iter_repo_files():
            rel = str(p.relative_to(ROOT))
            if p.suffix.lower() in SKIP_SUFFIX:
                continue
            for n in needles:
                if n in rel:
                    errors.append(f"PII in path `{rel}`: {n}")
            raw = p.read_bytes()
            if p.suffix.lower() in TEXT_SUFFIX:
                text = raw.decode("utf-8", errors="replace")
                for n in needles:
                    if n not in text:
                        continue
                    # 参考文献行豁免：引用第三方论文时出现同名作者属正常情况
                    # 文献类型标记可能是 [J]、[J/OL]、[C] 等，用前缀模式匹配
                    hits = [ln for ln in text.splitlines() if n in ln]
                    if hits and all(REF_MARK.search(ln) for ln in hits):
                        continue
                    errors.append(f"PII in `{rel}`: {n}")
            else:
                for n in needles:
                    b = n.encode("utf-8")
                    b16 = n.encode("utf-16le")
                    if b in raw or b16 in raw:
                        errors.append(f"PII in binary `{rel}`: {n}")

    for w in warnings:
        print("WARN", w)
    for e in errors:
        print("ERROR", e)
    if errors:
        print(f"check_repo: {len(errors)} error(s), {len(warnings)} warning(s)")
        return 1
    print(f"check_repo: ok ({len(warnings)} warning(s))")
    return 0


if __name__ == "__main__":
    sys.exit(main())
