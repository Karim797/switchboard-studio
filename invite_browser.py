import os
from playwright.sync_api import sync_playwright
if __name__=="__main__":
    with sync_playwright() as pw:
     b=pw.chromium.launch(executable_path=os.getenv('CHROME_BIN'),args=['--no-sandbox'])
     h=b.new_page(permissions=['clipboard-read','clipboard-write'])
     h.goto('http://127.0.0.1:8588');h.set_default_timeout(3500)
     h.click('#hostPair');h.click('#copyCode')
     h.wait_for_function("document.querySelector('#copyCode').textContent==='Link copied'")
     link=h.evaluate("navigator.clipboard.readText()")
     assert '#duet=' in link
     g=b.new_page(viewport=dict(width=360,height=800));g.set_default_timeout(3500)
     g.goto(link)
     h.wait_for_function("document.querySelector('#reply').textContent.includes('Send the sound')")
     g.wait_for_function("document.querySelector('#reply').textContent.includes('pending')")
     assert '#' not in g.url
     assert g.evaluate('document.documentElement.scrollWidth<=innerWidth')
     g.close()
     h.wait_for_function("document.querySelector('#reply').textContent.includes('closed')")
     print('Guest link and disconnect recovery OK')
