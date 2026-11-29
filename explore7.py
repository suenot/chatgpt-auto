"""Read-only: conversation DOM structure of one chat (data-* attribute census + tail of main HTML)."""
import json, sys
from pathlib import Path
from common import launch

OUT = Path(sys.argv[1]); title = sys.argv[2]
JS = """() => {
  const main = document.querySelector('main') || document.body;
  const census = {};
  main.querySelectorAll('*').forEach(e => { for (const a of e.attributes) if (a.name.startsWith('data-') && !a.name.startsWith('data-composer')) { const k = a.name + (a.value.length < 25 ? '=' + a.value : ''); census[k] = (census[k] || 0) + 1; } });
  const strip = (el) => { const c = el.cloneNode(true);
    c.querySelectorAll('*').forEach(e => { for (const a of [...e.attributes]) { const n = a.name; if (!(n.startsWith('data-') || n.startsWith('aria-') || ['role','id'].includes(n))) e.removeAttribute(n); } });
    c.querySelectorAll('svg, img, canvas, table, ul, ol').forEach(s => s.replaceWith(document.createComment(s.tagName)));
    return c.outerHTML; };
  const cand = main.querySelectorAll('[data-chatgpt-search-unit-key], [data-content-search-unit-key]');
  const lastEls = [...cand].map(e => JSON.stringify({tag: e.tagName, attrs: [...e.attributes].map(a => a.name + '=' + a.value.slice(0, 50)), parent: e.parentElement.tagName + ' ' + [...e.parentElement.attributes].map(a => a.name + '=' + a.value.slice(0, 30)).join(' ').slice(0, 200), textHead: e.innerText.slice(0, 80), textLen: e.innerText.length, textTail: e.innerText.slice(-80)}));
  return {census: Object.entries(census).sort((a, b) => b[1] - a[1]).slice(0, 60), nCand: cand.length, lastEls};
}"""
with launch() as ctx:
    page = ctx.pages[0] if ctx.pages else ctx.new_page()
    page.goto("https://chatgpt.com/", wait_until="commit", timeout=60000)
    page.wait_for_selector('[data-sidebar-project-container-id="pinned"] a[href^="/c/"]', timeout=60000)
    page.wait_for_timeout(1500)
    href = page.evaluate("(t) => { const a = [...document.querySelectorAll('[data-sidebar-project-container-id=\"pinned\"] a[href^=\"/c/\"]')].find(a => a.getAttribute('aria-label') === t); return a && a.getAttribute('href'); }", title)
    p = ctx.new_page()
    p.goto("https://chatgpt.com" + href, wait_until="commit", timeout=60000)
    p.wait_for_selector('[contenteditable="true"][role="textbox"]', timeout=60000)
    try: p.wait_for_selector('[data-chatgpt-search-unit-key], [data-content-search-unit-key]', timeout=40000)
    except Exception as e: print("no unit", e)
    p.wait_for_timeout(3000)
    res = p.evaluate(JS)
    res["effort"] = p.evaluate("() => (document.querySelector('[data-selected-reasoning-effort]')||{}).dataset?.selectedReasoningEffort")
    (OUT / "explore7.json").write_text(json.dumps(res, ensure_ascii=False, indent=1))
    print(json.dumps({"census": res["census"], "nCand": res["nCand"], "effort": res["effort"]}, ensure_ascii=False))
