# DeepSeek Harness

参考 [官方指令加载模块](https://github.com/deepseek-ai/deepseek-harness/blob/master/packages/context/agent-instructions/README.md)。本地用户指令链可能同时包括 `~/.dsh/AGENTS.md` 和 `~/.agents/AGENTS.md`。先检查两处是否已接入。远程执行时另核对实际运行主机，不能假定两端共享目录。

仅在当前版本确认加载的 `~/.dsh/AGENTS.md` 中按 [安装指南](../INSTALL.md) 写入一次。不要同时写通用入口。若已有共享入口加载了同一规则，复用并验证即可。新会话检查规则是否出现一次且完整。
