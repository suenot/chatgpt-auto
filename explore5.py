"""Read-only: restore home effort to medium, menu of an unpinned row, rename UI of a pinned row (Escape, nothing saved)."""
import json, sys
from pathlib import Path
from common import launch

OUT = Path(sys.argv[1])
COMPOSER = '[contenteditable="true"][role="textbox"][aria-label="Ask ChatGPT"]'
res = {}
ITEMS = """() => [...document.querySelectorAll('[role=menu] [role=menuitem]')].filter(e => e.offsetParent !== null).map(e => e.innerText.trim().replace(/\\n/g, ' ').slice(0, 40))"""
with launch() as ctx:
    page = ctx.pages[0] if ctx.pages else ctx.new_page()
    page.goto("https://chatgpt.com/", wait_until="commit", timeout=60000)
    page.wait_for_selector(COMPOSER, timeout=60000)
    page.wait_for_timeout(3000)
    eff = lambda: page.evaluate("() => (document.querySelector('[data-selected-reasoning-effort]')||{}).dataset?.selectedReasoningEffort")
    res["effort_before"] = eff()
    if res["effort_before"] != "medium":
        page.locator('[data-composer-model-picker] button').first.click(); page.wait_for_timeout(700)
        page.locator('[role=slider]').first.focus()
        for _ in range(3):
            if eff() == "medium": break
            page.keyboard.press("ArrowLeft"); page.wait_for_timeout(400)
        page.keyboard.press("Escape"); page.wait_for_timeout(300)
    res["effort_after"] = eff()
    # unpinned row (first in Recents)
    rec = page.locator('[data-sidebar-archive-chatgpt-id]:not([data-sidebar-project-container-id="pinned"] *)').first
    rec_id = rec.get_attribute("data-sidebar-archive-chatgpt-id")
    rec.hover(); page.wait_for_timeout(300)
    rec.locator('button[aria-label="Chat actions"]').click(); page.wait_for_timeout(700)
    res["recent_row"] = rec.get_attribute("aria-label")
    res["recent_menu"] = page.evaluate(ITEMS)
    page.screenshot(path=str(OUT / "recent_menu.png"))
    page.keyboard.press("Escape"); page.wait_for_timeout(400)
    # rename UI on a pinned row
    row = page.locator('[data-sidebar-project-container-id="pinned"] [data-sidebar-archive-chatgpt-id]').first
    row.hover(); page.wait_for_timeout(300)
    row.locator('button[aria-label="Chat actions"]').click(); page.wait_for_timeout(700)
    page.get_by_role("menuitem").filter(has_text="Rename").first.click(); page.wait_for_timeout(800)
    res["rename_ui"] = page.evaluate("""() => { const a = document.activeElement; return {tag: a.tagName, type: a.getAttribute('type'), val: a.value, aria: a.getAttribute('aria-label'), html: a.outerHTML.replace(/ class="[^"]*"/g, '').slice(0, 300), dialog: !!document.querySelector('[role=dialog]')}; }""")
    page.screenshot(path=str(OUT / "rename.png"))
    page.keyboard.press("Escape"); page.wait_for_timeout(500)
    res["title_after_escape"] = row.get_attribute("aria-label")
    (OUT / "explore5.json").write_text(json.dumps(res, ensure_ascii=False, indent=1))
    print(json.dumps(res, ensure_ascii=False))
