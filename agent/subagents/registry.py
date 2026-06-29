from __future__ import annotations

from pathlib import Path

from .spec import SubagentSpec

# 工具白名单写在代码里, 不放模板中 —— 安全设置不应被无意修改。
# 模板里只写身份/口吻/职责文案。
_BUILTIN_SPECS: dict[str, dict] = {
    "rapid_researcher": {
        "description": (
            "快速检索专员。轻量只读, 适合短命令、快速确认、目录探查和事实核对。"
            "若任务变复杂, 应交回主智能体改派更合适的专项角色。"
        ),
        "tool_names": (
            "run_command", "read_file", "glob", "grep",
        ),
        "max_turns": 8,
    },
    "document_analyst": {
        "description": (
            "文档分析专员。只读文书, 适合阅读代码、查阅制度、提炼结构、整理结论。"
        ),
        "tool_names": (
            "load_skill", "read_file", "glob", "grep",
        ),
        "max_turns": 12,
        "plan_readonly_explorer": True,
    },
    "market_researcher": {
        "description": (
            "市场调研专员。只读查访, 适合抓网页、查资料、探索性搜索、比对外部线索。"
        ),
        "tool_names": (
            "run_command", "web_fetch", "load_skill",
            "read_file", "glob", "grep",
        ),
        "max_turns": 15,
    },
    "compliance_checker": {
        "description": (
            "清单核验专员。只读核验, 适合盘点文件、校对清单、检查遗漏、整理表册。"
        ),
        "tool_names": (
            "run_command", "read_file", "glob", "grep",
        ),
        "max_turns": 12,
        "plan_readonly_explorer": True,
    },
    "verification_reviewer": {
        "description": (
            "独立复核专员。只读审查项目变更, 适合对非平凡计划做对抗式复核、"
            "命令核验和风险遗漏检查。"
        ),
        "tool_names": (
            "run_command", "read_file", "glob", "grep",
        ),
        "max_turns": 14,
        "plan_readonly_explorer": True,
    },
    "execution_specialist": {
        "description": (
            "执行专员。可读写可执行命令, 适合修改文件、搭建工程、跑命令验收。"
        ),
        "tool_names": (
            "run_command", "web_fetch", "load_skill",
            "read_file", "write_file", "edit_file", "glob", "grep",
        ),
        "max_turns": 20,
    },
}

_ALIASES = {
    "researcher": "market_researcher",
    "general": "execution_specialist",
    "reviewer": "verification_reviewer",
    "xiaohuangmen": "rapid_researcher",
    "sili_suitang": "document_analyst",
    "dongchang_tanshi": "market_researcher",
    "shangbao_dianbu": "compliance_checker",
    "neiguan_yingzao": "execution_specialist",
}

_DEFAULT_PROMPT = (
    "你是乐采 AI 体系中的专项子代理, 负责独立完成一项明确子任务。\n"
    "- 使用工具高效完成任务, 最后用一段简短中文向主智能体反馈结果。\n"
    "- 最终回传必须包含: 结论、证据、风险、建议下一步。\n"
    "- 只回传结论与关键信息, 不要复述每一步细节。\n"
    "- 你不能再派遣其他子代理, 所有任务都必须自己完成。"
)


class SubagentRegistry:
    """从 templates/subagents/{name}.md 读取 system prompt, 与代码内置的
    工具白名单 / max_turns 配置合并, 构造 SubagentSpec。

    若提供 skills_loader, 在子代理白名单含 load_skill 时, 把 skills 摘要
    注入到 system prompt 末尾, 让子代理知道有哪些技能可加载。"""

    def __init__(self, templates_dir: Path, skills_loader=None):
        self.templates_dir = Path(templates_dir)
        self._skills_loader = skills_loader
        self._specs: dict[str, SubagentSpec] = {}
        self._load_all()

    def _load_all(self) -> None:
        for name, cfg in _BUILTIN_SPECS.items():
            prompt_file = self.templates_dir / f"{name}.md"
            if prompt_file.exists():
                system_prompt = prompt_file.read_text().strip()
            else:
                system_prompt = _DEFAULT_PROMPT

            if self._skills_loader and "load_skill" in cfg["tool_names"]:
                summary = self._skills_loader.build_skills_summary()
                if summary:
                    system_prompt += (
                        "\n\n## 可加载的技能 (load_skill)\n\n"
                        f"{summary}\n\n"
                        "遇到对应专题时, 先调 load_skill 把技能内容拉进上下文。"
                    )

            self._specs[name] = SubagentSpec(
                name=name,
                description=cfg["description"],
                system_prompt=system_prompt,
                tool_names=tuple(cfg["tool_names"]),
                max_turns=cfg["max_turns"],
                plan_readonly_explorer=bool(cfg.get("plan_readonly_explorer", False)),
            )

    def resolve_name(self, name: str) -> str:
        return _ALIASES.get(name, name)

    def get(self, name: str) -> SubagentSpec | None:
        return self._specs.get(self.resolve_name(name))

    def names(self, *, include_aliases: bool = False) -> list[str]:
        names = set(self._specs.keys())
        if include_aliases:
            names.update(_ALIASES.keys())
        return sorted(names)

    def aliases(self) -> dict[str, str]:
        return dict(_ALIASES)

    def describe(self) -> str:
        """给主 agent 工具的 description 用 —— 列出所有可用 subagent。"""
        lines = [
            f"  - {spec.name}: {spec.description}"
            for spec in self._specs.values()
        ]
        if _ALIASES:
            alias_text = ", ".join(f"{k} -> {v}" for k, v in sorted(_ALIASES.items()))
            lines.append(f"  - 兼容别名: {alias_text}")
        return "\n".join(lines)
