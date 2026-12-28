# cross-agent-memory-kit

[简体中文](README.md) · [Installation](INSTALL.md) · [Compatibility](docs/verification.md) · [First use](onboarding/README.md) · [Pinned version](https://github.com/jiutinglifeng/cross-agent-memory-kit/blob/5c41aef59aac634e0939bc308eb80a1649f08d65/INSTALL.md) · [MIT](LICENSE)

**cross-agent-memory-kit is a local memory system shared across AI coding agents and sessions.** When you start a new chat or switch assistants, you can keep your working preferences, look up why a project decision was made and pick up unfinished work.

The system consists of a set of memory rules and a folder of Markdown files. **The core has no extra dependencies, database or background service.** You can inspect the files on your computer with any text editor.

## How to use it

Send this message to your agent. It needs access to the link, permission to read and write local files, and a way to load user instructions in new sessions.

```text
Install https://github.com/jiutinglifeng/cross-agent-memory-kit for me.
Follow INSTALL.md, preserve my existing rules and memories, and guide me through verification in English.
```

The first installation creates an empty store. Start from scratch, [import existing notes](import/README.md) or [build a profile](import/profile.md) from your own conversations. A short interview can replace history analysis. Review entries before saving. Skip this step any time and ask the agent to resume onboarding later.

Open a fresh session to [verify the rules and file access](docs/verification.md). Even one agent can carry memory across sessions. Detailed guides are in Chinese.

**To connect a second agent**, send it the same message and select the existing store. Both assistants need read and write access to the same directory.

## How does a new session find my memories?

**The client loads the rules at startup. The agent reads individual entries as needed.** During installation, the agent fills in the local paths to the store and guides in the [rule template](core/rules.md), then appends that block to its user instructions. In a new session you usually don't need to ask it to read memory first.

| When | What the main session does |
|---|---|
| Before the first task | Reads the global index at `data/MEMORY.md` and the current profile if enabled |
| When opening a project | Checks the project root to distinguish projects with the same name, then reads the project index and finds the latest handoff for the task |
| When answering a question | Follows relevant summaries and links, checking when each entry applies. The full store and chat history stay out of the context window |
| When you make or revise a decision | Saves the decision and its rationale in a separate Markdown file and updates the index. Work in progress goes in a handoff |

Agents share files directly. Once one agent saves an entry, another can see it on its next read. Open sessions don't receive live updates. Ask the agent to reread the index if needed.

## Where is each agent configured?

Installation only changes the assistants you select. The agent shows the proposed changes, backs up existing instructions and preserves their contents. Native memory settings stay unchanged. Follow the links for details.

| Agent | Default instruction file | What the installer checks |
|---|---|---|
| [Claude Code](adapters/claude-code.md) | `~/.claude/CLAUDE.md` | If set, `CLAUDE_CONFIG_DIR` determines which directory contains `CLAUDE.md` |
| [Codex](adapters/codex.md) | `~/.codex/AGENTS.md` | Respects `CODEX_HOME`. A nonempty `AGENTS.override.md` in that directory takes precedence |
| [DeepSeek Harness](adapters/deepseek-harness.md) | `~/.dsh/AGENTS.md` | Also checks `~/.agents/AGENTS.md` to avoid duplicates. The two roots can be set with `DSH_HOME` and `DSH_AGENTS_HOME` |
| [Antigravity](adapters/antigravity.md) | `~/.gemini/AGENTS.md` | Multiple rule files may load together, so the installer checks other sources including `GEMINI.md` |

If an agent knows the path but can't read the store, check its permission to access files outside the project. A remote agent may not have access to files on your machine. See [verification and troubleshooting](docs/verification.md).

## Where are the files stored?

The default location is `.cross-agent-memory-kit` in your home directory, shown as `~` below. **An empty `data/` starts with just `MEMORY.md` and `manual.md`.** The agent creates entries and project directories as needed.

```text
~/.cross-agent-memory-kit/
├── data/                         Private memory store
│   ├── MEMORY.md                 Global index
│   ├── manual.md                 Reading and writing conventions
│   ├── global/                   Shared preferences, facts and optional profile
│   └── projects/<project-id>/
│       ├── MEMORY.md             Project index
│       ├── <topic>-<id>.md       One project entry
│       └── handoffs/             Handoffs organized by task
├── kit/<version-id>/             Local guides, templates and optional tools
└── setup/                        Installation records and configuration backups
```

Back up the entire `data/` directory to keep the entries as well as the indexes. Uninstalling preserves your memories by default. Keep `setup/` private because it can contain personal configuration. The kit never automatically uploads memories to this GitHub repository.

## A complete workflow

The following planetarium project is fictional.

**1. Record a decision in Claude Code.** During everyday work, the agent follows the rules to save durable information. You can also ask it explicitly.

> Remember that the star chart needs a dark background for projection at the planetarium. I haven't checked the legend yet. Please leave a handoff.

**2. Continue in Codex.** Open the same project in a new session.

> Resume the star chart export. Why did we choose that background? What still needs checking?

Codex should find the projection requirement in the project notes and the pending legend check in the handoff.

**3. Update the decision.** If the chart is later destined for print, explain the new background requirement and why it changed. The agent preserves the earlier decision and points the index to the new entry. If you notice gaps or duplicates, ask the agent to [reconcile the index](docs/maintenance.md).

---

Git is optional for syncing across devices. Bulk extraction of Claude Code history requires Python 3.9 or later. Reading and writing use your model allowance. Cloud models may receive selected content. Setup guides cover four clients. Verify behavior in the version you use.

[Design](docs/architecture.md) · [Maintenance and removal](docs/maintenance.md)
