# Changelog

ChatGPT Auto workspace: the bot, the MCP server (`mcp/`) and the website (`website/`). Format: [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), versions: [SemVer](https://semver.org/). The version lives in `VERSION`. Each component keeps its own changelog; a workspace release lists the component versions it pins.

## [Unreleased]

## [0.9.0] - 2026-12-04

### Changed
- Public release. The workspace, mcp and website repos are public on GitHub under the MIT license. The site's closing block now links to the code instead of Telegram.
- Before publishing, the history of the workspace and mcp was rewritten once more: real chat titles in examples and docstrings became neutral ones, and personal paths became placeholders. The workspace and mcp repos on GitHub were recreated from the clean history, so no old commit can be fetched by its ID. Commit IDs changed; all tags point to the rewritten commits.
- README in English for people who find the repo: what it is, install, connecting Claude Code or Codex, running the worker on macOS, Windows and Linux, how it works, CMDOP.
- `run.sh` runs on Linux too (`caffeinate` only where it exists); the LaunchAgent template uses `/path/to/chatgpt-auto`.
- Website 1.4.0: audit fixes (self-hosted fonts and GSAP, strict CSP and security headers, link-preview image and icons, robots and sitemap, hreflang and canonical, a 404 page, no-JS fallbacks, a skip link, a shorter meta description) and the GitHub link. Deployed to https://chatgpt-auto.suenot.com.
- mcp 0.2.0: README, MIT license, `ORCHESTRATOR.local.md` for your own orchestrator rules.

### Added
- MIT license.

Pins: website v1.4.0, mcp v0.2.0.

## [0.8.0] - 2026-12-04

### Changed
- Website 1.3.0: the hero now shows the whole chain, "Claude runs ChatGPT. ChatGPT runs your computer.", with a live diagram from Claude Code through chatgpt-auto to ChatGPT and through cmdop to your computer. The CMDOP section is cut to one sentence, the install command and the guide link. Deployed to https://chatgpt-auto.suenot.com.

Pins: website v1.3.0, mcp v0.1.0.

## [0.7.0] - 2026-12-04

### Added
- CMDOP (https://cmdop.ai) as an optional, recommended companion: "Claude runs ChatGPT through chatgpt-auto, ChatGPT runs your computer through CMDOP". Website 1.2.0 has a section on it (deployed to https://chatgpt-auto.suenot.com) and the README explains how to set it up. CMDOP supports macOS and Linux; it has no Windows build yet.

Pins: website v1.2.0, mcp v0.1.0.

## [0.6.1] - 2026-12-04

### Changed
- The workspace and its components are on GitHub as private repos: `suenot/chatgpt-auto`, `suenot/chatgpt-auto-mcp`, `suenot/chatgpt-auto-website`. Submodule URLs are relative, so a clone over SSH or HTTPS fetches them the same way.
- mcp v0.1.0: first versioned release, with its own changelog.

### Removed
- Private runtime data is gone from the whole git history of the workspace and mcp: a screenshot of the ChatGPT window, chat titles and IDs (`state.json`, `mode.json`) and personal task prompts (`tasks/`). These files stay local and are now ignored.

Pins: website v1.1.0, mcp v0.1.0.

## [0.6.0] - 2026-12-04

### Changed
- Website 1.1.0: "Runs on your Mac" now cycles Mac, Windows PC and server, and a contact block at the bottom sends readers who want the tool to the author on Telegram (t.me/suenot). Deployed to https://chatgpt-auto.suenot.com.

Pins: website v1.1.0, mcp cea637a (untagged).

## [0.5.0] - 2026-12-04

### Added
- The website is published at https://chatgpt-auto.suenot.com: Vercel project `chatgpt-auto` in team `kupi`, deployed with the Vercel CLI, DNS CNAME in Cloudflare (DNS-only). Recorded in infra-data (`chatgpt-auto-website`, `chatgpt-auto-vercel`).

### Fixed
- Website 1.0.2: the footer version shows on the published site too.

Pins: website v1.0.2, mcp cea637a (untagged).

## [0.4.0] - 2026-12-04

### Changed
- Website rebuilt (website v1.0.0): the page now explains the real product, a terminal agent running ChatGPT chats through the `chatgpt-bot` MCP server in manual mode, instead of an autopilot that answers "continue".

Pins: website v1.0.0 (7158129), mcp cea637a (untagged).

## [0.3.1] - 2026-12-03

### Changed
- MCP: reply identity safeguards. A finished answer counts only when its request ID, prompt hash and user message key match the active request; an unverified send is never resent.

## [0.3.0] - 2026-12-02

### Added
- Pictures in finished answers are saved next to the Markdown, with a technical check and a light/dark preview.
- `run.sh` restarts the worker after a crash; LaunchAgent template starts it at login.
- Unpinned orchestration: chats created through MCP are tracked by ID without pinning.

### Changed
- Sends are paced at least 25 s apart across all chats; a failed step dumps HTML and a screenshot.
- Workspace split into submodules: `mcp/` (bot and MCP server) and `website/`.

## [0.2.0] - 2026-11-30

### Added
- Orchestrator mode: manual mode by default, answer cards, MCP server `chatgpt-bot` (chats, pending, wait, read, send, handoff, new_chat, dismiss, set_mode).
- Paused mode for chats waiting on the owner; `replace_draft` clears a stuck composer draft.

## [0.1.0] - 2026-11-29

### Added
- Camoufox bot for pinned ChatGPT chats: one tab, human typing, hand-off to a fresh chat.
- Realtime command inbox: `task.py` delegates new chats and messages to the running bot.
- Try again on load-error pages, 3 clicks per visit, per-chat backoff from 1 min to 6 h.
