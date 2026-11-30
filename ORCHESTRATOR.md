# Orchestrator mode (default)

The bot (bot.py) owns Camoufox. Claude drives it through the MCP server `chatgpt-bot` (mcp_server.py, registered in the user config).
mode.json: default "manual" + fallback_min 30 (the bot falls back to auto-continue if no decision for 30 min). "auto" stays as the old mode.

Loop (/loop or /goal): `wait()` -> for each card in the result: decide from head/tail, `read(chat, offset, limit)` only when the card is not enough ->
`send` (own text or a plain "continue"), `handoff` (twice: ask, then open the new chat), `new_chat`, or `dismiss`. Then `wait()` again.

Context hygiene
- State lives in files, not in the session: `chats/<name>/brief.md` (goal, status, last decision, next step), updated after each decision. A new session starts from the briefs.
- One chat at a time. Cards first; full answers in slices of ~4000 chars; never paste a full answer into the conversation.
- Routine turns (no question, no blocker, no error): send a short continue and move on. Judgment only where a card shows a question, a blocker, "done", or iteration 3 (handoff).
- Restart the orchestrator session every few hours; nothing is lost.
