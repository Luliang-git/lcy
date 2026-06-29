from __future__ import annotations

from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
SCAN_ROOTS = [
    REPO_ROOT / "agent",
    REPO_ROOT / "templates",
    REPO_ROOT / "desktop",
    REPO_ROOT / "desktop-pet",
    REPO_ROOT / "README.md",
]
BANNED = (
    "Emperor Agent",
    "皇帝智能体",
    "奉天承运皇帝诏曰",
    "李公公",
    "大内总管",
    "小太监",
    "皇上",
)


def test_user_visible_surfaces_do_not_contain_legacy_branding() -> None:
    hits: list[str] = []
    for root in SCAN_ROOTS:
        paths = [root] if root.is_file() else [p for p in root.rglob("*") if p.is_file()]
        for path in paths:
            if any(part in {"node_modules", "out", "dist", "__pycache__"} for part in path.parts):
                continue
            try:
                text = path.read_text(encoding="utf-8")
            except Exception:
                continue
            for banned in BANNED:
                if banned in text:
                    hits.append(f"{path.relative_to(REPO_ROOT)} -> {banned}")
    assert not hits, "legacy branding remains:\n" + "\n".join(hits[:50])
