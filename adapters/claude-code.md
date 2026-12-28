# Claude Code

查阅 [Claude Code 的用户级指令](https://code.claude.com/docs/en/memory)。用户级入口通常为 `~/.claude/CLAUDE.md`，设置 `CLAUDE_CONFIG_DIR` 时使用该目录内的 `CLAUDE.md`。

检查入口是否已通过其他规则接入同一库，避免重复。按 [安装指南](../INSTALL.md) 追加独立标记块，保留原有导入与原生记忆。不要用导入语法引用 D 中的任何文件。无需开启命令行工具。

用户级入口不存在时在有效配置根创建 CLAUDE.md。不要把 D、B 或 K 放入自动加载的 rules 目录。文件中的块级 HTML 注释可能不可见，用标题中的版本和正文首尾标识核验。发现已有规则引用同一套记忆时停下确认，避免重复导入。

在实际使用的客户端新建会话，核对规则标识与文件权限。若用户要求导入历史，另走 [导入流程](../import/README.md)。
