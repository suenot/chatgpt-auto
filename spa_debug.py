"""After an SPA click on a pinned chat: which contenteditable exists, does COMPOSER match, does wait_for_selector see it?"""
import time, json
from common import launch
from chatgpt import COMPOSER, HOME, PINNED_LINKS

DUMP = """() => [...document.querySelectorAll('[contenteditable]')].map(e => ({tag: e.tagName, ce: e.getAttribute('contenteditable'), role: e.getAttribute('role'), aria: e.getAttribute('aria-label'), vis: !!(e.offsetWidth || e.offsetHeight), inForm: !!e.closest('form')}))"""
with launch() as ctx:
    page = ctx.pages[0] if ctx.pages else ctx.new_page()
    page.goto(HOME, wait_until="commit", timeout=60000)
    page.wait_for_selector(PINNED_LINKS, timeout=60000); time.sleep(2)
    print("home contenteditables:", json.dumps(page.evaluate(DUMP)), flush=True)
    for title in ["notes 4", "research 2"]:
        link = page.locator(f'{PINNED_LINKS}[aria-label="{title}"]').first
        t = time.time(); link.click()
        for sec in (1, 3, 6):
            time.sleep(sec if sec == 1 else sec - (1 if sec == 3 else 3))
            print(title, f"t+{time.time()-t:.0f}s path:", page.evaluate("() => location.pathname"), "match:", page.evaluate("(s) => !!document.querySelector(s)", COMPOSER), "dump:", json.dumps(page.evaluate(DUMP)), flush=True)
        for st in ("attached", "visible"):
            t2 = time.time()
            try: page.wait_for_selector(COMPOSER, state=st, timeout=8000); r = "ok"
            except Exception as e: r = "FAIL"
            print(title, "wait_for_selector state=" + st, r, f"{time.time()-t2:.1f}s", flush=True)
