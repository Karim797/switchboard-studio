"""Optional smoke check. Run uvicorn on 8588 and install playwright and Chromium."""
from playwright.sync_api import sync_playwright
import os
url="http://127.0.0.1:8588/"
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=os.getenv("CHROME_BIN"),args=["--no-sandbox"])
    errors=[]
    def page(width,link):
        p=browser.new_page(viewport=dict(width=width,height=1000),permissions=["clipboard-read","clipboard-write"])
        p.on("pageerror",lambda e:print(e) or errors.append(str(e)))
        p.set_default_timeout(2500)
        p.goto(link)
        return p
    def play(p,digits):
        for d in digits:
            old=p.locator("#code").inner_text()
            p.locator(f'[data-digit="{d}"]').click()
            p.wait_for_function("old=>document.querySelector('#code').textContent!==old",arg=old)
            assert p.evaluate("document.documentElement.scrollWidth<=innerWidth")
    a=page(1280,url+"#wire=0305804000")
    play(a,"4132")
    a.locator("#share").click()
    link=a.evaluate("navigator.clipboard.readText()")
    assert link.startswith(url+'#wire=')
    b=page(390,link)
    b.wait_for_selector("body[data-wire=receive]")
    assert 'LOW' not in b.locator("#stave").inner_text().upper()
    play(b,"312")
    b.screenshot(path="previews/phone.png",full_page=True)
    play(b,"111")
    assert 'snaps' in b.locator("#reply").inner_text()
    play(b,"231")
    assert b.locator('#clock').inner_text()=='12:02 AM'
    play(a,"123231")
    a.screenshot(path="previews/daybreak.png",full_page=True)
    assert not errors,errors
    print("Independent contexts, clipboard, rollback, dawn OK")
    browser.close()
