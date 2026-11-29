"""Read-only: leftovers of test chats, pinned list, composer effort. Sends nothing, creates nothing."""
import time
import chatgpt as cg
from common import launch

with launch() as ctx:
    page = ctx.pages[0] if ctx.pages else ctx.new_page()
    page.goto(cg.HOME, wait_until="commit", timeout=60000)
    cg.wait_for(page, "(s) => !!document.querySelector(s)", cg.PINNED_LINKS, 60, what="sidebar")
    time.sleep(3)
    rows = page.evaluate("() => [...document.querySelectorAll('[data-sidebar-archive-chatgpt-id]')].map(e => e.getAttribute('aria-label'))")
    print("pinned:", [p['title'] for p in cg.pinned(page)], flush=True)
    print("rows total:", len(rows), "test-like:", [r for r in rows if r and ('тест' in r.lower() or 'selftest' in r.lower() or 'test' in r.lower())], flush=True)
    print("home composer default:", cg.read_best(page), flush=True)
