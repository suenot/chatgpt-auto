"""One-time: set GPT-6.2 + maximum Thinking effort as the account default. After this the bot never touches the picker."""
import time
import chatgpt as cg
from common import launch

with launch() as ctx:
    page = ctx.pages[0] if ctx.pages else ctx.new_page()
    page.goto(cg.HOME, wait_until="commit", timeout=60000)
    cg.wait_for(page, "(s) => [...document.querySelectorAll(s)].some(e => e.offsetWidth || e.offsetHeight)", cg.COMPOSER, 60, what="composer")
    time.sleep(3)
    print("before:", cg.read_best(page), flush=True)
    print("configure:", cg.configure_best(page), flush=True)
    page.goto(cg.HOME, wait_until="commit", timeout=60000)           # reload: does it persist?
    cg.wait_for(page, "(s) => [...document.querySelectorAll(s)].some(e => e.offsetWidth || e.offsetHeight)", cg.COMPOSER, 60, what="composer")
    time.sleep(3)
    print("after reload:", cg.read_best(page), flush=True)
