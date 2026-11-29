"""Does a minimized/hidden Camoufox window break Playwright waits (rAF) and clicks?"""
import subprocess, time
from common import launch
from chatgpt import COMPOSER, HOME

def sh(*a):
    r = subprocess.run(list(a), capture_output=True, text=True)
    return (r.stdout + r.stderr).strip()
def timed(label, fn):
    t = time.time()
    try: fn(); r = "ok"
    except Exception as e: r = "FAIL " + str(e).splitlines()[0][:70]
    print(f"{label}: {r} ({time.time() - t:.1f}s)", flush=True)

with launch() as ctx:
    page = ctx.pages[0] if ctx.pages else ctx.new_page()
    page.goto(HOME, wait_until="commit", timeout=60000)
    page.wait_for_selector(COMPOSER, timeout=60000); time.sleep(2)
    names = sh("osascript", "-e", 'tell application "System Events" to get name of every process whose background only is false')
    print("gui procs:", names, flush=True)
    cand = [n.strip() for n in names.split(",") if "camou" in n.lower() or "nightly" in n.lower() or n.strip().lower() == "firefox"]
    print("candidates:", cand, flush=True)
    for n in cand:
        print("minimize", n, "->", sh("osascript", "-e", f'tell application "System Events" to tell process "{n}" to set value of attribute "AXMinimized" of every window to true'), flush=True)
        print("hide", n, "->", sh("osascript", "-e", f'tell application "System Events" to set visible of process "{n}" to false'), flush=True)
    time.sleep(3)
    print("visible after:", page.evaluate("() => [document.hidden, document.visibilityState, document.hasFocus()]"), flush=True)
    timed("wait_for_selector(visible)", lambda: page.wait_for_selector(COMPOSER, timeout=6000))
    timed("rAF in page", lambda: page.evaluate("() => Promise.race([new Promise(r => requestAnimationFrame(() => r('raf'))), new Promise((_, j) => setTimeout(() => j(new Error('no rAF in 4s')), 4000))])"))
    timed("locator.click(composer)", lambda: page.locator(COMPOSER).first.click(timeout=6000))
    timed("evaluate", lambda: page.evaluate("() => 1"))
