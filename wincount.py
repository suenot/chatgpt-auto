import subprocess, sys
from common import launch
AS = 'tell application "System Events" to get {name, (count of windows)} of every process whose background only is false'
def wins(): return subprocess.run(["osascript", "-e", AS], capture_output=True, text=True).stdout.strip() or "?"
with launch() as ctx:
    page = ctx.pages[0] if ctx.pages else ctx.new_page()
    page.goto("about:blank"); page.wait_for_timeout(2500)
    print("1 page :", wins(), flush=True)
    p2 = ctx.new_page(); p2.goto("about:blank"); page.wait_for_timeout(1500)
    p3 = ctx.new_page(); p3.goto("about:blank"); page.wait_for_timeout(1500)
    print("3 pages:", wins(), "| ctx.pages =", len(ctx.pages), flush=True)
