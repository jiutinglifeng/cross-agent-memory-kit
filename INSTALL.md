# cross-agent-memory-kit 安装指南 · v1.0.0

给执行安装的主 Agent。使用用户的语言。先区分咨询、首次安装、接入另一宿主、修复和升级。只在用户要求安装或修改时动手。默认接入当前宿主，其他宿主可稍后单独接入。只读本指南不构成执行授权。

## 1. 确认发行版本

- 从 GitHub 仓库首页进入时，读取仓库默认分支，再取该分支当前提交的完整 SHA。可用 GitHub 仓库页面及提交永久链接，或访问 `https://api.github.com/repos/jiutinglifeng/cross-agent-memory-kit` 的 `default_branch` 和该地址后接 `/commits/<分支>` 的 `sha`。带分支或标签的地址也先解析到提交。给定完整提交则沿用。
- 按同一个提交重新读取本指南和配套文件。原文地址为 `https://raw.githubusercontent.com/jiutinglifeng/cross-agent-memory-kit/<完整提交>/<相对路径>`。网络不可用时可使用用户指定的完整本地发行目录。离线且不知提交时使用新的本地版本目录名并标明来源未知，不伪造提交。
- 只取下表清单中的普通文件，保留相对路径。可用同一提交的源码压缩包，排除顶层包名后逐项复制。不要复制 Git 元数据、跟随链接、执行安装脚本或把网页 HTML 当原文。文件不可读、版本不一致或缺失时先说明原因并暂停。只取文件不需要登录其他产品或提供密钥。

| 目录 | 安装清单 |
|---|---|
| 根目录 | INSTALL.md、LICENSE |
| core | rules.md、manual.md、MEMORY.md、.gitattributes |
| adapters | claude-code.md、codex.md、deepseek-harness.md、antigravity.md、generic.md |
| onboarding | README.md、environment.md、initialization.md、completion.md |
| import | README.md、native-memory.md、extract-claude.py、analysis.md、questionnaire.md、profile.md、templates/review.md |
| docs | verification.md、maintenance.md、architecture.md |

## 2. 安装前先读

依次读[首次引导](onboarding/README.md)、[环境检查](onboarding/environment.md)、对应宿主说明、[规则](core/rules.md)、[手册](core/manual.md)、[空索引](core/MEMORY.md)和[恢复方法](docs/maintenance.md)。下文用 D 表示私人数据目录，K 表示当前版本的本地指南目录，B 表示安装记录和备份目录。先确认路径和权限，向用户说明将修改的文件，已有指令的变更需展示差异并取得同意。

## 3. 按顺序执行

1. **备份。** 在 B 下为本次改动创建唯一的私有目录。记录时间、宿主、来源、版本、D 和 K、规则入口路径、改前存在性、权限、编码和换行格式。原样备份将修改的文件，包含将替换的旧块。不要把私人内容回显给用户或放入发行目录。无法安全备份就停止。完全相同的安装只做检查，不反复备份。
2. **保留本地指南。** 把清单中的文件存到 K。已存在且逐项相同则复用，有差异时不要覆盖。核对路径、版本及文件内容，保持核心模板原样。日常只按需读 K。可选的 Python 工具仅在用户选择历史提炼并授权后运行。
3. **新建或复用 D。** 首次创建私有目录，仅复制 K 下的 `core/manual.md` 与 `core/MEMORY.md` 到 D 根目录，按原文件名保存。空索引应只有标题和空小节。已有库保留索引和全部数据，只核对手册的版本和正文，比较时仅统一换行。缺手册、缺索引、手册有差异时暂停，按[维护指南](docs/maintenance.md)处理。不要重新初始化。
4. **接入规则。** 在 K 的规则模板副本中分别将 `{{CAMK_DATA}}`、`{{CAMK_KIT}}` 替换为 D、K 的绝对路径，各替换一次。只把替换后的完整标记块放入一个生效入口。入口不存在时按宿主说明创建。保留已有文字、编码、权限和换行风格，以独立段落追加。记录实际新增字节，包括前后分隔换行，留在 B。原文结构不明、代码块未闭合或出现重复标记就暂停。完全相同则跳过，有差异按升级处理。不可把 D 内文件或整份 K 导入启动指令。
5. **复读。** 写前核对原件自备份后未变。写后检查标记块唯一、无未替换占位符、块外内容不变、K 的文件齐全、D 的索引可读。出现失败时停止后续步骤，按备份仅回退本次修改，保留新增用户数据。按已完成、未完成和恢复位置报告，不能宣称接入成功。
6. **交给用户选择。** 按[首次引导](onboarding/README.md)完成文件检查、初始化选择、新会话验证和结果交付。新库即使用户没提迁移也要主动介绍一次选项，停下来等选择。用户要求直接空库或明确跳过则尊重选择。接入已有库不重复画像或迁移。
