import os
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.getenv('CHROME_BIN'),args=['--no-sandbox'])
 h,g=[b.new_page(viewport={'width':w,'height':940}) for w in [1280,360]]
 def wait(p,word):
  p.wait_for_function("s=>document.querySelector('#reply').textContent.includes(s)",arg=word)
  assert p.evaluate("document.documentElement.scrollWidth<=innerWidth")
 def say(p,word):p.fill('#words',word);p.press('#words','Enter')
 for p in (h,g):
  p.set_default_timeout(4300);p.goto('http://127.0.0.1:8588');wait(p,'Blackwater')
 t=h.inner_text('#code')
 h.click('#hostEcho');wait(h,'line code')
 g.click('#joinPair');wait(g,'six digits');say(g,h.inner_text('#pairNumber'))
 wait(h,'Invent')
 for dt in (0,220,620,220,220):
  h.wait_for_timeout(dt);h.click('[data-digit="1"]')
 wait(g,'Echo these')
 assert g.locator('#echoBar div').get_attribute('aria-label')=='short, long, short, short'
 g.click('[data-digit="7"]');g.wait_for_timeout(450)
 if os.getenv('PROOF'):g.screenshot(path='Echo.png',full_page=True)
 say(g,'short short long short');wait(g,'gap 2')
 say(g,'short long short short');wait(g,'Good match')
 say(g,'long short long long');wait(h,'Echo these')
 say(h,'long short long long')
 for p in (h,g):wait(p,'Both signals matched')
 h.click('[data-digit="0"]');wait(g,'closed')
 assert t==h.inner_text('#code')
 h.click('#hostEcho');wait(h,'line code')
 with h.context.expect_page() as child:h.click('#secondLine')
 second=child.value;second.set_default_timeout(4000)
 wait(second,'partner');wait(h,'Invent')
 assert not h.is_visible('#secondLine')
 second.close();wait(h,'closed')
 print('Two-way echo, retry, handover, solo restoration passed')
