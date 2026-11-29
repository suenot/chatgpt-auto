"""Dump composer and sidebar-row DOM for a running chat vs an idle chat."""
import json, sys
from pathlib import Path
from common import launch

OUT = Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
JS = r"""(chatId) => {
  const strip = (el) => { const c = el.cloneNode(true);
    c.querySelectorAll('*').forEach(e => { for (const a of [...e.attributes]) { const n = a.name;
      if (!(n.startsWith('data-') || n.startsWith('aria-') || ['role','type','id','contenteditable','placeholder','href','name'].includes(n))) e.removeAttribute(n); } });
    c.querySelectorAll('svg').forEach(s => s.replaceWith(document.createComment('svg')));
    return c.outerHTML; };
  // composer: find the element carrying the 'Ask ChatGPT' placeholder
  let ph = [...document.querySelectorAll('[data-placeholder],[placeholder]')].find(e => /Ask ChatGPT/i.test(e.getAttribute('data-placeholder') || e.getAttribute('placeholder') || ''));
  let comp = ph; for (let i = 0; i < 6 && comp && comp.parentElement; i++) comp = comp.parentElement;
  const row = document.querySelector('[data-sidebar-archive-chatgpt-id="' + chatId + '"]');
  return { placeholderTag: ph && ph.tagName, placeholderAttrs: ph && [...ph.attributes].map(a => a.name + '=' + a.value.slice(0, 60)),
           composer: comp ? strip(comp) : null, row: row ? strip(row) : null };
}"""
with launch() as ctx:
    page = ctx.pages[0] if ctx.pages else ctx.new_page()
    page.goto("https://chatgpt.com/", wait_until="domcontentloaded")
    page.wait_for_timeout(6000)
    pinned = page.evaluate("""() => [...document.querySelectorAll('[data-sidebar-project-container-id="pinned"] a[href^="/c/"]')].map(a => ({href: a.getAttribute('href'), title: a.getAttribute('aria-label')}))""")
    res = {}
    for c in pinned:
        p = ctx.new_page()
        p.goto("https://chatgpt.com" + c["href"], wait_until="domcontentloaded")
        p.wait_for_timeout(7000)
        cid = c["href"].split("/c/")[1]
        res[c["title"]] = p.evaluate(JS, cid)
    (OUT / "dom.json").write_text(json.dumps(res, ensure_ascii=False, indent=1))
    print("ok")
