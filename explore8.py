"""Read-only: the effort/model popover on a fresh home page. Nothing is sent."""
import json, time
import chatgpt as cg
from common import launch

with launch() as ctx:
    page = ctx.pages[0] if ctx.pages else ctx.new_page()
    page.goto(cg.HOME, wait_until="commit", timeout=60000)
    cg.wait_for(page, "(s) => !!document.querySelector(s)", cg.COMPOSER, 60, what="composer"); time.sleep(3)
    eff = lambda: page.evaluate("() => { const e = [...document.querySelectorAll('[data-selected-reasoning-effort]')].filter(e => e.offsetWidth || e.offsetHeight)[0]; return e ? [e.dataset.selectedReasoningEffort, e.innerText.trim()] : null; }")
    print("pill before:", eff(), flush=True)
    page.locator("[data-composer-model-picker] button >> visible=true").first.click(); time.sleep(1.0)
    pop = page.evaluate("""() => { const vis = e => !!(e.offsetWidth || e.offsetHeight);
      const sl = [...document.querySelectorAll('[role=slider]')];
      const menus = [...document.querySelectorAll('[role=menu],[role=dialog],[data-radix-popper-content-wrapper]')].filter(vis).map(m => ({role: m.getAttribute('role'), text: m.innerText.slice(0, 300)}));
      const radios = [...document.querySelectorAll('[role=menuitemradio]')].map(e => ({t: e.innerText.replace(/\\n/g, ' | ').slice(0, 60), checked: e.getAttribute('aria-checked'), vis: vis(e)}));
      return {sliders: sl.map(s => ({vis: vis(s), now: s.getAttribute('aria-valuenow'), min: s.getAttribute('aria-valuemin'), max: s.getAttribute('aria-valuemax'), parent: (s.closest('[role=dialog],[role=menu],[data-radix-popper-content-wrapper],div') || {}).innerText})), menus, radios}; }""")
    print(json.dumps(pop, ensure_ascii=False, indent=1), flush=True)
    page.screenshot(path="discovery/pop0.png")
    # push the slider to the end and read what the UI says
    page.locator("[role=slider]").first.focus()
    seen = []
    for _ in range(5):
        page.keyboard.press("ArrowRight"); time.sleep(0.5)
        seen.append([page.evaluate("() => document.querySelector('[role=slider]').getAttribute('aria-valuenow')"), eff()])
    print("ArrowRight x5:", seen, flush=True)
    page.screenshot(path="discovery/pop_max.png")
    page.evaluate("() => { const p = document.querySelector('[role=slider]').closest('div'); }")
    popup_text = page.evaluate("() => { const s = document.querySelector('[role=slider]'); let e = s; for (let i = 0; i < 6 && e.parentElement; i++) e = e.parentElement; return e.innerText; }")
    print("popover text at max:", repr(popup_text), flush=True)
    # restore the home default (medium) so the account default is not changed
    for _ in range(5):
        page.keyboard.press("ArrowLeft"); time.sleep(0.4)
    print("after ArrowLeft x5:", eff(), flush=True)
    page.keyboard.press("ArrowRight"); time.sleep(0.4)
    print("one ArrowRight:", eff(), flush=True)
    page.keyboard.press("Escape")
