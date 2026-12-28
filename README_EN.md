# Agent Memory Kit

[简体中文](README.md) · [Installation](INSTALL.md) · [Compatibility and checks](docs/verification.md) · [MIT](LICENSE)

Look up the reasoning behind a project decision made in Claude Code when you switch to Codex. Leave a handoff so a new session can pick up unfinished work.

Agents share a local directory of readable Markdown files. **The core needs no additional runtime, database or background process.** You can inspect each entry in a text editor.

## Installation

Send this line to an agent that can open links, edit local files and load persistent instructions. The detailed guides are in Chinese. Your agent can walk you through them in English.

```text
Please follow https://github.com/jiutinglifeng/agent-memory-kit/blob/48094e56ed87ace7935f31416ffea6e1990e1416/INSTALL.md to install shared memory for this agent. Preserve my existing rules and data, explain the steps in English and guide me through verification.
```

The agent identifies the active instruction file, lists the changes and backs up affected files. A new store starts empty in `~/agent-memory-kit/data` or a private location of your choice. If you skip import, the installation leaves your chat history unread. To connect another agent, send it the same line and check that both use the same directory. For offline setup, download the same version and point the agent at the local [INSTALL.md](INSTALL.md).

## How it works

```text
Claude Code    Codex    DeepSeek Harness    Antigravity
     └───────────┴──────────────┴───────────────┘
            Each host loads the same rules
                         ↓
            The active agent reads and writes
                         ↓
        Global index, project notes and handoffs
```

A session starts with the global index and your current profile if enabled. For project tasks, the agent checks the project index and latest matching handoff. It uses summaries to select relevant entries. Only the rules go into startup instructions. Memory entries cannot grant permissions.

Each memory has its own file. Shared preferences live in the global directory, while technical decisions stay with the project. Handoffs track unfinished work by task so parallel efforts stay separate.

## Everyday use

1. **Verify the setup.** Start a fresh session and [check](docs/verification.md) that the rules loaded and the agent can read and write the directory.
2. **Choose a starting point.** Start empty or [import your own material](import/README.md). You can [build a profile](import/profile.md) from selected conversations or a short questionnaire. Review the proposed entries before the agent saves them.
3. **Record decisions.** The agent follows the rules to save durable information. You can explicitly ask it to remember important decisions. When a decision changes, explain why. The old file stays available and the index points to the new version.
4. **Switch sessions or agents.** Ask for a handoff before leaving. Name the project and task in the next session so the agent can check the current state before continuing.

**Fictional example**

> In one session, say “Remember that star charts use a dark background for projection at the planetarium. Put the remaining legend check in the handoff.”
>
> Open the same project in another connected agent and ask “Resume the star chart export. Why did we choose that background, and which check is still pending?”

## Limits

On one machine the agents share files directly. Ask an open session to reread the index if another session makes changes. Git is optional for syncing across devices. The optional Claude Code history extractor requires Python 3.9 or later. Reading and writing consume model context and usage. A cloud model may receive selected content. Interruptions or concurrent edits can leave gaps. Ask the agent to [reconcile the index](docs/maintenance.md) if needed.

[Design](docs/architecture.md) · [Upgrades and removal](docs/maintenance.md)
