# ChatGPT Auto

A local MCP server that lets Claude Code or Codex run many ChatGPT chats on your own ChatGPT subscription, with no API key. One Camoufox browser window types the prompts, waits until each answer is complete and checked, and hands it back to your agent. Your agent decides what to ask next.

Site: https://chatgpt-auto.suenot.com

Not affiliated with OpenAI. It drives the ChatGPT web app in your own signed-in browser profile, so ChatGPT's terms and usage limits apply to your account as usual.

## What is here

| Path | What it is |
|---|---|
| `mcp/` | The worker (`bot.py`), the `task.py` CLI and the `chatgpt-bot` MCP server. Submodule: [suenot/chatgpt-auto-mcp](https://github.com/suenot/chatgpt-auto-mcp) |
| `website/` | The site. Submodule: [suenot/chatgpt-auto-website](https://github.com/suenot/chatgpt-auto-website) |
| `bot.py`, `login.py`, `task.py`, `mcp_server.py` | Symlinks into `mcp/`, so commands run from the workspace root |
| `run.sh` | Keeps the worker running and restarts it after a crash |
| `launchd/` | A macOS LaunchAgent template that starts `run.sh` at login |

Runtime files live in the workspace root and never go into git: `profile/` (the signed-in browser profile), `mode.json`, `state.json`, `status.json`, `inbox/`, `results/`, `replies/`, `tasks/`, `logs/`. Set `CHATGPT_AUTO_ROOT` to keep them somewhere else.

## Install

Needs Python 3.12, git and a ChatGPT account.

```sh
git clone --recurse-submodules https://github.com/suenot/chatgpt-auto.git
cd chatgpt-auto
python3.12 -m venv .venv
.venv/bin/python -m pip install -r mcp/requirements.txt
.venv/bin/python -m camoufox fetch
.venv/bin/python login.py      # sign in to ChatGPT in the window that opens, then close it
```

## Connect your agent

```sh
claude mcp add chatgpt-bot -- "$PWD/.venv/bin/python" "$PWD/mcp_server.py"   # Claude Code
codex mcp add chatgpt-bot -- "$PWD/.venv/bin/python" "$PWD/mcp_server.py"    # Codex
```

The server reads `mcp/ORCHESTRATOR.md` and sends it to your agent as instructions. Put your own rules (tools, paths, habits) in `mcp/ORCHESTRATOR.local.md`: it is not tracked and is appended when present.

## Run the worker

```sh
./run.sh        # restarts the worker after a crash
touch STOP      # clean stop
```

Start at login on macOS:

```sh
sed "s#/path/to/chatgpt-auto#$PWD#g" launchd/local.chatgpt-auto.bot.plist > ~/Library/LaunchAgents/local.chatgpt-auto.bot.plist
launchctl load ~/Library/LaunchAgents/local.chatgpt-auto.bot.plist
```

On Windows, git may check the root symlinks out as plain files, so run the scripts in `mcp/` directly: `.venv\Scripts\python mcp\login.py`, `.venv\Scripts\python mcp\bot.py`, and register `mcp\mcp_server.py`. They still keep runtime files in the workspace root.

On a Linux server the browser needs a display: run the worker under a virtual one, for example `xvfb-run -a ./run.sh`, and sign in once through a display you can see (VNC, or sign in on a desktop and copy `profile/`).

## How it works

The worker owns the browser. The MCP server never touches it: it talks to the worker through plain files (`inbox/` and `results/` for commands, `replies/<chat>/` for finished answers). An answer counts only when generation has stopped, the text is stable, and it follows the exact message that was sent (request ID, prompt hash, message key). Prompts are typed at about 400 characters a minute, at least 25 s apart.

MCP tools: `new_chat`, `send`, `wait`, `pending`, `read`, `chats`, `handoff`, `dismiss`, `set_mode`, `result`. Manual mode is the default: nothing is sent unless your agent sends it.

## Optional: CMDOP

With [CMDOP](https://cmdop.ai), ChatGPT can work on your computer too: read files, run commands and jobs with the rights you give it. Claude runs ChatGPT through chatgpt-auto, ChatGPT runs your computer through CMDOP. Install it on macOS from https://cmdop.ai/download or on Linux with `curl -fsSL https://install.cmdop.ai | sh` (no Windows build yet). Then add your CMDOP MCP server in ChatGPT with the address from the CMDOP page, and start a worker chat's task with "work through cmdop mcp".

## Versions

The workspace has its own version (`VERSION`, `CHANGELOG.md`); each release lists the component versions it pins. `mcp/` and `website/` keep their own changelogs.

## License

[MIT](LICENSE)
