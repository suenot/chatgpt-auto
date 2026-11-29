"""Open each pinned chat in its own tab, report generation state and composer controls."""
import json, sys
from pathlib import Path
from common import launch

OUT = Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
PINNED = """() => [...document.querySelectorAll('[data-sidebar-project-container-id="pinned"] a[href^="/c/"]')]
  .map(a => ({href: a.getAttribute('href'), title: a.getAttribute('aria-label')}))"""
STATE = """() => {
  const ta = document.querySelector('#prompt-textarea');
  const form = ta ? (ta.closest('form') || ta.parentElement.parentElement.parentElement) : null;
  const btns = form ? [...form.querySelectorAll('button')].map(b => ({t: b.getAttribute('data-testid'), a: b.getAttribute('aria-label'), dis: b.disabled})) : [];
  const turns = [...document.querySelectorAll('[data-message-author-role]')];
  const last = turns[turns.length - 1];
  return {
    url: location.href, title: document.title,
    composer: !!ta, composerTag: ta && ta.tagName, composerEditable: ta && ta.getAttribute('contenteditable'),
    stop: !!document.querySelector('[data-testid="stop-button"]'),
    btns, nTurns: turns.length,
    lastRole: last && last.getAttribute('data-message-author-role'),
    lastText: last ? last.innerText.slice(-300) : null,
    testids: [...new Set([...document.querySelectorAll('[data-testid]')].map(e => e.getAttribute('data-testid')))].slice(0, 60),
  };
}"""
with launch() as ctx:
    page = ctx.pages[0] if ctx.pages else ctx.new_page()
    page.goto("https://chatgpt.com/", wait_until="domcontentloaded")
    page.wait_for_timeout(6000)
    pinned = page.evaluate(PINNED)
    print("pinned", json.dumps(pinned))
    res = []
    for i, c in enumerate(pinned):
        p = ctx.new_page()
        p.goto("https://chatgpt.com" + c["href"], wait_until="domcontentloaded")
        p.wait_for_timeout(7000)
        s = p.evaluate(STATE); s["title_sidebar"] = c["title"]
        res.append(s)
        p.screenshot(path=str(OUT / f"chat{i}.png"))
    (OUT / "chats.json").write_text(json.dumps(res, ensure_ascii=False, indent=1))
    print("ok")
