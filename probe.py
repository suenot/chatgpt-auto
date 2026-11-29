"""Watch pinned chats ~100s; dump trailing composer controls + sidebar row each time they change."""
import json, sys, time
from pathlib import Path
from common import launch

OUT = Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
JS = r"""(chatId) => {
  const strip = (el) => { const c = el.cloneNode(true);
    c.querySelectorAll('*').forEach(e => { const isSvg = e.tagName.toLowerCase() === 'svg'; const cls = isSvg ? e.getAttribute('class') : null;
      for (const a of [...e.attributes]) { const n = a.name;
        if (!(n.startsWith('data-') || n.startsWith('aria-') || ['role','type','id','contenteditable','href','name'].includes(n))) e.removeAttribute(n); }
      if (cls) e.setAttribute('class', cls); });
    c.querySelectorAll('svg > *').forEach(s => s.remove());
    return c.outerHTML; };
  const trail = document.querySelector('[data-composer-trailing-controls]');
  const row = document.querySelector('[data-sidebar-archive-chatgpt-id="' + chatId + '"]');
  const turns = [...document.querySelectorAll('[data-message-author-role]')];
  return { trail: trail ? strip(trail) : null, row: row ? strip(row) : null,
           labels: trail ? [...trail.querySelectorAll('button')].map(b => (b.getAttribute('aria-label') || '') + '|' + (b.getAttribute('data-testid') || '')) : [],
           nTurns: turns.length, hasStopTestid: !!document.querySelector('[data-testid="stop-button"]') };
}"""
with launch() as ctx:
    page = ctx.pages[0] if ctx.pages else ctx.new_page()
    page.goto("https://chatgpt.com/", wait_until="domcontentloaded")
    page.wait_for_timeout(6000)
    pinned = page.evaluate("""() => [...document.querySelectorAll('[data-sidebar-project-container-id="pinned"] a[href^="/c/"]')].map(a => ({href: a.getAttribute('href'), title: a.getAttribute('aria-label')}))""")
    tabs = []
    for c in pinned:
        p = ctx.new_page()
        for attempt in range(3):
            try:
                p.goto("https://chatgpt.com" + c["href"], wait_until="commit", timeout=60000)
                p.wait_for_selector('[contenteditable="true"][role="textbox"]', timeout=60000)
                break
            except Exception as e:
                print("nav retry", c["title"], attempt, str(e)[:80], flush=True)
        tabs.append((c, p))
    time.sleep(8)
    last = {}; log = []
    t_end = time.time() + 100
    while time.time() < t_end:
        for c, p in tabs:
            cid = c["href"].split("/c/")[1]
            try: s = p.evaluate(JS, cid)
            except Exception as e: s = {"err": str(e)}
            sig = json.dumps([s.get("labels"), s.get("hasStopTestid"), (s.get("row") or "").count("<svg")])
            if last.get(c["title"]) != sig:
                last[c["title"]] = sig
                log.append({"t": round(time.time() % 10000, 1), "title": c["title"], "sig": sig, "trail": s.get("trail"), "row": s.get("row")})
                print(c["title"], sig, flush=True)
        time.sleep(4)
    (OUT / "probe.json").write_text(json.dumps(log, ensure_ascii=False, indent=1))
    print("ok")
