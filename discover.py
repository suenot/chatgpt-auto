"""Dump the ChatGPT sidebar so pinned-chat selectors can be written from the real DOM."""
import json, sys
from pathlib import Path
from common import launch

OUT = Path(sys.argv[1])
OUT.mkdir(parents=True, exist_ok=True)

with launch() as ctx:
    page = ctx.pages[0] if ctx.pages else ctx.new_page()
    page.goto("https://chatgpt.com/", wait_until="domcontentloaded")
    page.wait_for_timeout(8000)
    info = page.evaluate("""() => ({
        url: location.href, lang: document.documentElement.lang,
        screen: [screen.width, screen.height], inner: [innerWidth, innerHeight],
        hasComposer: !!document.querySelector('#prompt-textarea'),
        links: [...document.querySelectorAll('a[href^="/c/"]')].map(a => ({
            href: a.getAttribute('href'), text: a.innerText.trim().slice(0, 80),
            path: (() => { const p=[]; let e=a; for (let i=0;i<7&&e;i++,e=e.parentElement) p.push(e.tagName+(e.id?'#'+e.id:'')+(e.getAttribute('data-testid')?'[t='+e.getAttribute('data-testid')+']':'')); return p.join('<'); })()
        })),
        navText: (document.querySelector('nav')||{}).innerText || ''
    })""")
    (OUT / "info.json").write_text(json.dumps(info, ensure_ascii=False, indent=1))
    nav = page.evaluate("() => (document.querySelector('nav')||document.body).outerHTML")
    (OUT / "nav.html").write_text(nav)
    page.screenshot(path=str(OUT / "shot.png"))
    print("done", info["url"], info["screen"], info["inner"], len(info["links"]))
