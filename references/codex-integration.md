# Codex 集成基线

本 Skill 按 2026 年 6 月的 Codex 官方文档设计。

## Goal

- `/goal <objective>` 设置持久目标。
- `/goal` 查看目标。
- `/goal pause`、`/goal resume`、`/goal clear` 控制目标。
- Objective 最多 4,000 字符；长协议应放到项目文件中，由 Goal 引用。

## Hook

- Hook 默认启用。
- 项目级位置可以是 `<repo>/.codex/hooks.json`。
- 项目级 Hook 只在项目受信任后加载。
- 新增或变化的命令 Hook 必须在 `/hooks` 中审核和信任。
- 同一事件的多个匹配命令 Hook 会并发启动，因此本 Skill 每个 matcher group 只配置一个入口脚本。
- Stop Hook 的 `decision:block` 会创建新 continuation，本 Skill 明确禁用该行为。

## Project-scoped agents

自定义 Agent 放在：

```text
<repo>/.codex/agents/*.toml
```

每个文件至少包含：

- `name`
- `description`
- `developer_instructions`

## Automation

Automation 可用于定时巡检或报告，但不应与 `/goal` 同时承担内部循环驱动。

## 官方入口

- Codex Hooks: `https://developers.openai.com/codex/hooks`
- Follow a goal: `https://developers.openai.com/codex/use-cases/follow-goals`
- Slash commands: `https://developers.openai.com/codex/cli/slash-commands`
- Subagents: `https://developers.openai.com/codex/subagents`
- Automations: `https://developers.openai.com/codex/app/automations`

客户端能力可能继续变化。安装后仍应运行能力报告，并以当前版本文档为准。
