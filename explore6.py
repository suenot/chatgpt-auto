"""Read-only: message DOM (roles, last assistant text, code blocks) in each pinned chat."""
import json, sys
from pathlib import Path
from common import launch

OUT = Path(sys.argv[1])
JS = """() => {
  const roles = [...document.querySelectorAll('[data-message-author-role]')];
  const last = roles[roles.length - 1];
  const asst = roles.filter(e => e.getAttribute('data-message-author-role') === 'assistant');
  const la = asst[asst.length - 1];
  const pres = la ? [...la.querySelectorAll('pre')].map(p => ({code: !!p.querySelector('code'), len: p.innerText.length, head: p.innerText.slice(0, 60)})) : [];
  const turnsAlt = document.querySelectorAll('article, [data-testid^="conversation-turn"]').length;
  return {nRoles: roles.length, lastRole: last && last.getAttribute('data-message-author-role'), asstLen: la ? la.innerText.length : null,
          asstTail: la ? la.innerText.slice(-150) : null, pres, turnsAlt,
          errBanner: [...document.querySelectorAll('[role=alert]')].map(e => e.innerText.slice(0, 120)),
          title: document.title, effort: (document.querySelector('[data-selected-reasoning-effort]')||{}).dataset?.selectedReasoningEffort};
}"""
with launch() as ctx:
    page = ctx.pages[0] if ctx.pages else ctx.new_page()
    page.goto("https://chatgpt.com/", wait_until="commit", timeout=60000)
    page.wait_for_selector('[data-sidebar-project-container-id="pinned"] a[href^="/c/"]', timeout=60000)
    page.wait_for_timeout(2000)
    pinned = page.evaluate("""() => [...document.querySelectorAll('[data-sidebar-project-container-id="pinned"] a[href^="/c/"]')].map(a => ({href: a.getAttribute('href'), title: a.getAttribute('aria-label')}))""")
    out = {}
    for c in pinned:
        p = ctx.new_page()
        p.goto("https://chatgpt.com" + c["href"], wait_until="commit", timeout=60000)
        p.wait_for_selector('[contenteditable="true"][role="textbox"]', timeout=60000)
        p.wait_for_timeout(6000)
        out[c["title"]] = p.evaluate(JS)
        p.close()
    (OUT / "explore6.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
    print(json.dumps(out, ensure_ascii=False))
