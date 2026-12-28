# DeepSeek Harness

参考[官方指令加载模块](https://github.com/deepseek-ai/deepseek-harness/blob/master/packages/context/agent-instructions/README.md)。区分本机指令链与执行主机追加的规则。

1. 本机先看实际宿主进程使用的 `DSH_HOME` 与 `DSH_AGENTS_HOME`。未设置时分别用 `~/.dsh`、`~/.agents`。只检查这些位置的 AGENTS.md，不输出环境变量清单。桌面进程与当前终端可能不同，不能核实时以宿主诊断或用户指定的有效位置为准。
2. 两个入口都可能加载。专用入口优先作为写入位置，共享入口只检查是否已有相同接入。已经接入时先复用，不要两处同时追加。若现有共享入口会影响其他产品，先解释影响范围并确认。
3. 选择远程执行主机时需另行检查其主目录下的 `.dsh/AGENTS.md` 与 `.agents/AGENTS.md`。不要把本机变量直接套到远端。若主机看到的 D 和 K 不同，先解决路径可见性，不擅自同步数据。
4. 回到[安装步骤](../INSTALL.md)。重开会话查看首尾、版本与加载次数。重复时核对本机和远端的实际入口，读不到数据时再检查 D 的访问范围。
