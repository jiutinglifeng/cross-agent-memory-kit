# cross-agent-memory-kit

[English](README_EN.md) · [安装指南](INSTALL.md) · [兼容性](docs/verification.md) · [首次引导](onboarding/README.md) · [固定版本](https://github.com/jiutinglifeng/cross-agent-memory-kit/blob/5c41aef59aac634e0939bc308eb80a1649f08d65/INSTALL.md) · [MIT](LICENSE)

**cross-agent-memory-kit 是一套跨 Agent、跨会话的本地记忆系统。** 它让多个 AI 编程助手共用一份记忆。新开对话或换用另一个助手时，你可以沿用之前的工作偏好，查到项目决定背后的理由，接着做上次没完成的工作。

整套系统由一组记忆管理规则和一个 Markdown 文件夹组成。**核心功能零额外依赖，无需数据库或常驻程序。** 记忆保存在你的电脑上，可以直接用文本编辑器查看。

## 怎么用

把下面这句话发给你正在使用的 Agent。它需要能打开链接、读写本地文件，并在新会话中加载用户指令。

```text
帮我安装 https://github.com/jiutinglifeng/cross-agent-memory-kit
请按仓库里的 INSTALL.md 操作，保留我已有的规则和记忆，装好后带我验证。
```

首次安装默认创建空库。你可以[导入已有记忆](import/README.md)，也可以通过历史对话或简短问答[建立用户画像](import/profile.md)。导入内容由你审核后再写入。第一次跳过，以后说“补做首次引导”就能继续。

装好后新开会话，[检查规则和读写权限](docs/verification.md)。只用一个 Agent，也可以跨会话保留记忆。

**接入第二个 Agent** 时，把同一条安装指令发给它，选择已有记忆库。两个助手需要读写同一个目录。

## 新会话怎样自动读到记忆？

**新会话自动加载规则，处理任务时按需读取记忆。** 安装时，Agent 把记忆库和本地指南的路径填进[规则模板](core/rules.md)，再将这段规则追加到用户级指令文件里。编程助手每次新开会话都会读取这份文件，因此你通常不用再提醒它“先读记忆”。

| 什么时候 | 主会话的操作 |
|---|---|
| 处理第一项任务前 | 读取全局索引 `data/MEMORY.md`。如果你启用了用户画像，同时读取当前版本 |
| 进入项目时 | 先核对项目根目录，避免混用同名项目的记忆。再读项目索引，查找与当前任务匹配的最新交接 |
| 处理具体问题时 | 根据索引里的摘要和链接，打开相关记忆，核对适用条件。无需把整库或全部聊天记录放进上下文 |
| 做出决定或纠正旧结论时 | 把结论和理由写入独立的 Markdown 文件，更新索引。临时工作进度单独写入交接 |

一个 Agent 写入文件后，另一个下次读取时就能看到。已打开的会话不会自动刷新，必要时请它重读索引。

## 各个 Agent 配在哪里？

安装时只接入你选定的助手。修改前会展示差异、备份已有指令，保留原生记忆设置。点击名称可查看接入步骤。

| Agent | 默认写入位置 | 安装时还要检查 |
|---|---|---|
| [Claude Code](adapters/claude-code.md) | `~/.claude/CLAUDE.md` | 若设置了 `CLAUDE_CONFIG_DIR`，使用该目录里的 `CLAUDE.md` |
| [Codex](adapters/codex.md) | `~/.codex/AGENTS.md` | 若设置了 `CODEX_HOME`，以该目录为准。同目录下非空的 `AGENTS.override.md` 优先 |
| [DeepSeek Harness](adapters/deepseek-harness.md) | `~/.dsh/AGENTS.md` | 同时检查 `~/.agents/AGENTS.md`，避免重复。两个目录可由 `DSH_HOME` 和 `DSH_AGENTS_HOME` 指定 |
| [Antigravity](adapters/antigravity.md) | `~/.gemini/AGENTS.md` | 多个规则文件可能同时生效，先检查 `GEMINI.md` 等入口 |

规则已加载却读不到记忆？先[检查文件权限](docs/verification.md)。沙箱可能限制项目外访问，远程 Agent 也未必能看到本机目录。

## 记忆存在哪里？

默认保存在 `~/.cross-agent-memory-kit/data/`，`~` 表示当前用户的主目录。新建空库时，`data/` 里只有索引和手册，记忆文件与项目目录按需创建。

```text
~/.cross-agent-memory-kit/
├── data/                         私人记忆库
│   ├── MEMORY.md                 全局索引
│   ├── manual.md                 记忆读写手册
│   ├── global/                   跨项目偏好、事实和可选的用户画像
│   └── projects/<项目标识>/
│       ├── MEMORY.md             项目索引
│       ├── <主题>-<编号>.md       一条项目记忆
│       └── handoffs/             按任务查找的交接记录
├── kit/<版本标识>/                本地指南、模板和可选工具
└── setup/                        安装记录与配置备份
```

**备份记忆时请复制整个 `data/`。** 索引只保存摘要和链接。卸载默认保留记忆，`setup/` 里的配置备份也请妥善保管。系统不会自动把记忆上传到 GitHub。

## 一次完整的使用流程

以下用一个虚构的天文馆项目演示。

**1. 在 Claude Code 里记录决定。** 日常工作中，Agent 会按规则记录有长期价值的信息。重要决定也可以明确告诉它。

> 记一下，这个项目的星图用深色背景，方便在天文馆投影。图例还没检查，先帮我写份交接。

**2. 在 Codex 里继续。** 打开同一个项目，新建会话。

> 接着做星图导出。上次为什么选这个背景？还有什么没检查？

接入正常时，Codex 应能从项目记忆查到投影需求，从交接里找到待检查的图例。

**3. 方案变化时更新记忆。** 如果后来改为纸质印刷，告诉 Agent 新的背景要求和原因。它会保留原决定，把索引指向新版。发现遗漏或重复时，可以请它[整理记忆](docs/maintenance.md)。

---

跨设备同步可选 Git，批量抽取 Claude Code 历史对话需要 Python 3.9 或更高版本。读写记忆会消耗会话额度，云端模型可能收到所读内容。四款工具均有接入说明，实际效果请按客户端版本验证。

[详细原理](docs/architecture.md) · [维护与卸载](docs/maintenance.md)
