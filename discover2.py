"""Dump the sidebar container that holds the Pinned section (classes stripped)."""
import sys
from pathlib import Path
from common import launch

OUT = Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
JS = """() => {
  const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  let n, hdr = null;
  while ((n = w.nextNode())) if (n.nodeValue.trim() === 'Pinned') { hdr = n.parentElement; break; }
  if (!hdr) return 'NO PINNED HEADER';
  let c = hdr;
  while (c && c.parentElement && c.querySelectorAll('a[href^="/c/"]').length < 15) c = c.parentElement;
  const clone = c.cloneNode(true);
  clone.querySelectorAll('*').forEach(e => { for (const a of [...e.attributes]) if (!['href','data-testid','role','aria-label','aria-expanded','data-sidebar-item','data-fill'].includes(a.name) && !a.name.startsWith('data-')) e.removeAttribute(a.name); });
  clone.querySelectorAll('svg').forEach(s => s.remove());
  return 'HEADER_TAG=' + hdr.tagName + ' CONTAINER=' + c.tagName + ' :: ' + clone.outerHTML;
}"""
with launch() as ctx:
    page = ctx.pages[0] if ctx.pages else ctx.new_page()
    page.goto("https://chatgpt.com/", wait_until="domcontentloaded")
    page.wait_for_timeout(7000)
    (OUT / "pinned.html").write_text(page.evaluate(JS))
    print("ok")
