"""Test typing + paste into the empty home composer (nothing is sent), dump row menu and model picker items."""
import json, sys
from pathlib import Path
from common import launch
from humantype import type_human

OUT = Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
COMPOSER = '[contenteditable="true"][role="textbox"][aria-label="Ask ChatGPT"]'
res = {}
with launch() as ctx:
    page = ctx.pages[0] if ctx.pages else ctx.new_page()
    page.goto("https://chatgpt.com/", wait_until="commit", timeout=60000)
    page.wait_for_selector(COMPOSER, timeout=60000)
    page.wait_for_timeout(3000)
    box = page.locator(COMPOSER).first
    box.click()
    text = "да, круто, мне нравится, продолжай"
    import time; t0 = time.time()
    type_human(page, text)
    res["typed_secs"] = round(time.time() - t0, 1)
    res["typed_text"] = page.evaluate("(s) => document.querySelector(s).innerText", COMPOSER)
    res["typed_ok"] = res["typed_text"].strip() == text
    page.screenshot(path=str(OUT / "typed.png"))
    page.keyboard.press("Meta+a"); page.keyboard.press("Backspace")
    page.wait_for_timeout(500)
    res["after_clear"] = page.evaluate("(s) => document.querySelector(s).innerText", COMPOSER)
    # paste test
    multi = "строка 1\nстрока 2\n\nстрока 4"
    page.evaluate("""([s, t]) => { const el = document.querySelector(s); el.focus();
        const dt = new DataTransfer(); dt.setData('text/plain', t);
        el.dispatchEvent(new ClipboardEvent('paste', {clipboardData: dt, bubbles: true, cancelable: true})); }""", [COMPOSER, multi])
    page.wait_for_timeout(800)
    res["paste_text"] = page.evaluate("(s) => document.querySelector(s).innerText", COMPOSER)
    res["paste_html"] = page.evaluate("(s) => document.querySelector(s).innerHTML", COMPOSER)
    page.keyboard.press("Meta+a"); page.keyboard.press("Backspace")
    page.wait_for_timeout(500)
    res["after_clear2"] = page.evaluate("(s) => document.querySelector(s).innerText", COMPOSER)
    # model picker
    page.locator('[data-composer-model-picker] button').first.click()
    page.wait_for_timeout(800)
    res["picker_items"] = page.evaluate("""() => [...document.querySelectorAll('[role=menu] [role=menuitem], [role=menu] [role=menuitemradio], [role=listbox] [role=option]')].map(e => ({role: e.getAttribute('role'), text: e.innerText.trim().slice(0, 80), checked: e.getAttribute('aria-checked'), sel: e.getAttribute('data-state')}))""")
    res["picker_html"] = page.evaluate("""() => { const m = document.querySelector('[role=menu]'); return m ? m.outerHTML.replace(/ class="[^"]*"/g, '').slice(0, 4000) : null; }""")
    page.screenshot(path=str(OUT / "picker.png"))
    page.keyboard.press("Escape"); page.wait_for_timeout(500)
    # row menu of first pinned chat
    row = page.locator('[data-sidebar-project-container-id="pinned"] [data-sidebar-archive-chatgpt-id]').first
    row.hover(); page.wait_for_timeout(400)
    row.locator('button[aria-label="Chat actions"]').click()
    page.wait_for_timeout(800)
    res["row_menu_items"] = page.evaluate("""() => [...document.querySelectorAll('[role=menu] [role=menuitem]')].map(e => e.innerText.trim().slice(0, 60))""")
    page.screenshot(path=str(OUT / "rowmenu.png"))
    page.keyboard.press("Escape")
    (OUT / "explore3.json").write_text(json.dumps(res, ensure_ascii=False, indent=1))
    print(json.dumps({k: v for k, v in res.items() if k != "picker_html" and k != "paste_html"}, ensure_ascii=False))
