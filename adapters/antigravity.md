# Antigravity

按 [Antigravity 规则文档](https://antigravity.google/docs/rules.md) 确认当前客户端。多个全局入口可能累加。检查 `~/.gemini/AGENTS.md`、`~/.gemini/GEMINI.md` 及当前版本会加载的其他全局规则是否已接入。

默认在 `~/.gemini/AGENTS.md` 一处按 [安装指南](../INSTALL.md) 追加块。该目录可能也供其他产品使用，存在跨产品影响时先说明并确认。检查完整规则的长度和末尾标识。不要改写其他入口。

分别验证 App、IDE 或命令行中实际使用的环境。规则加载成功仍可能没有 D 的访问权。不要为此启用全盘访问。
