# Codex

按 [Codex 指令查找规则](https://developers.openai.com/codex/guides/agents-md/) 确认当前环境的 `CODEX_HOME`，默认 `~/.codex`。先检查该目录中的 `AGENTS.override.md`，若非空，它优先于 `AGENTS.md`。只选当前生效的一个入口。

默认在 `AGENTS.md` 中使用 [安装指南](../INSTALL.md) 的独立标记块。临时覆盖文件生效时，先让用户决定保留临时配置还是恢复常规入口。不要新建 override 文件，不改配置文件。若全局文件是软链接，先确认实际维护位置和关联宿主。

用户没有个人入口时，经同意在实际 Codex 主目录新建 AGENTS.md，不向团队项目写入私有路径。检查现有覆盖文件是否临时生效。无法访问 D 或 K 时按实际权限提示处理，避免修改全局沙箱设置。

在目标项目新开本地会话，核实首尾和 D 的权限。远程环境或其他工作区需单独检查目录可见性。
