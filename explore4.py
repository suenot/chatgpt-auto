"""Slider (thinking effort) DOM + multi-line insert test. Nothing is sent."""
import json, sys
from pathlib import Path
from common import launch
from humantype import insert_paragraphs

OUT = Path(sys.argv[1])
COMPOSER = '[contenteditable="true"][role="textbox"][aria-label="Ask ChatGPT"]'
res = {}
with launch() as ctx:
    page = ctx.pages[0] if ctx.pages else ctx.new_page()
    page.goto("https://chatgpt.com/", wait_until="commit", timeout=60000)
    page.wait_for_selector(COMPOSER, timeout=60000)
    page.wait_for_timeout(3000)
    page.locator(COMPOSER).first.click()
    multi = "строка 1\nстрока 2\n\nстрока 4 " + "x" * 300
    insert_paragraphs(page, multi)
    page.wait_for_timeout(600)
    res["ins_text"] = page.evaluate("(s) => document.querySelector(s).innerText", COMPOSER)
    res["ins_ok"] = res["ins_text"].replace("\n", "") .strip() == multi.replace("\n", "").strip()
    res["ins_html_p"] = page.evaluate("(s) => [...document.querySelector(s).children].map(c => c.tagName + ':' + c.innerText.length)", COMPOSER)
    page.keyboard.press("Meta+a"); page.keyboard.press("Backspace"); page.wait_for_timeout(400)
    res["after_clear"] = page.evaluate("(s) => document.querySelector(s).innerText", COMPOSER)
    # slider
    page.locator('[data-composer-model-picker] button').first.click()
    page.wait_for_timeout(900)
    res["slider"] = page.evaluate("""() => [...document.querySelectorAll('[role=slider], input[type=range]')].map(e => ({tag: e.tagName, role: e.getAttribute('role'), now: e.getAttribute('aria-valuenow'), min: e.getAttribute('aria-valuemin'), max: e.getAttribute('aria-valuemax'), text: e.getAttribute('aria-valuetext'), label: e.getAttribute('aria-label'), val: e.value, html: e.outerHTML.slice(0, 300)}))""")
    sl = page.locator('[role=slider]').first
    seen = []
    if sl.count():
        sl.focus()
        for _ in range(6):
            page.keyboard.press("ArrowRight"); page.wait_for_timeout(300)
            seen.append(page.evaluate("""() => { const e = document.querySelector('[role=slider]'); const m = e.closest('[role=menu],[role=dialog],div'); return [e.getAttribute('aria-valuenow'), e.getAttribute('aria-valuetext'), (document.querySelector('[data-selected-reasoning-effort]')||{}).dataset?.selectedReasoningEffort, (document.querySelector('[data-composer-model-picker]')||{}).innerText]; }"""))
    res["arrow_seen"] = seen
    page.screenshot(path=str(OUT / "slider.png"))
    page.keyboard.press("Escape")
    (OUT / "explore4.json").write_text(json.dumps(res, ensure_ascii=False, indent=1))
    print(json.dumps(res, ensure_ascii=False))
