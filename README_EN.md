# cross-agent-memory-kit

[简体中文](README.md) · [Installation](INSTALL.md) · [Compatibility](docs/verification.md) · [First use](onboarding/README.md) · [Pinned version](https://github.com/jiutinglifeng/cross-agent-memory-kit/blob/3ec64fcdae59389126c80dbdc3178a8eee0ba9ad/INSTALL.md) · [MIT](LICENSE)

**cross-agent-memory-kit is a local memory system shared across AI coding agents and sessions.** When you start a new chat or switch assistants, you can keep your working preferences, look up why a project decision was made and pick up unfinished work.

The system consists of a set of memory rules and a folder of Markdown files. **The core has no extra dependencies, database or background service.** You can inspect the files on your computer with any text editor.

## How to use it

Send this message to your agent. It needs access to the link, permission to read and write local files, and a way to load user instructions in new sessions.

```text
Install https://github.com/jiutinglifeng/cross-agent-memory-kit for me.
Follow INSTALL.md, preserve my existing rules and memories, and guide me through verification in English.
```

On the first installation, the agent backs up the configuration files it needs to change and creates an empty store. Start from scratch, [import existing notes](import/README.md) or [build a profile](import/profile.md) from your own conversations. A short interview can replace history analysis. Review entries before saving. Skip this step any time and ask the agent to resume onboarding later.

Open a fresh session to [verify the rules and file access](docs/verification.md). Even one agent can carry memory across sessions. Detailed guides are in Chinese.

**To connect a second agent**, send it the same message and select the existing store. The default is `~/.cross-agent-memory-kit/data`. Agents using the same directory share updates without repeated exports and imports.

## How it works

```text
Claude Code     Codex     DeepSeek Harness     Antigravity
     └────────────┴──────────────┴──────────────────┘
                 Load the same memory rules
                            ↓
           The active agent reads and writes files
                            ↓
           Global notes · Project notes · Handoffs
```

The rules tell the agent when to read, what to remember and how to revise a decision. Shared preferences live in the global directory. Decisions and progress stay with the relevant project. Each entry has its own file. The `MEMORY.md` index lists summaries and links.

A new session starts with the global index and your profile if enabled. When you open a project, the agent checks its index and the latest handoff for the current task. It reads relevant entries on demand, so the full conversation history stays out of the context window.

## A complete workflow

The following planetarium project is fictional.

**1. Record a decision in Claude Code.** During everyday work, the agent follows the rules to save durable information. You can also ask it explicitly.

> Remember that the star chart needs a dark background for projection at the planetarium. I haven't checked the legend yet. Please leave a handoff.

**2. Continue in Codex.** Open the same project in a new session.

> Resume the star chart export. Why did we choose that background? What still needs checking?

Codex should find the projection requirement in the project notes and the pending legend check in the handoff.

**3. Update the decision.** If the chart is later destined for print, explain the new background requirement and why it changed. The agent preserves the earlier decision and points the index to the new entry. If you notice gaps or duplicates, ask the agent to [reconcile the index](docs/maintenance.md).

---

Agents on one machine share files directly. Git is optional for syncing across devices. Bulk extraction of Claude Code history requires Python 3.9 or later. Reading and writing use your model allowance. Cloud models may receive selected content. Setup guides cover four clients. Verify behavior in the version you use.

[Design](docs/architecture.md) · [Maintenance and removal](docs/maintenance.md)
