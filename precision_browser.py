import os
from playwright.sync_api import sync_playwright
from story import Story, LINES
from memory import encode
with sync_playwright() as w:
 b=w.chromium.launch(executable_path=os.getenv('CHROME_BIN'),args=['--no-sandbox'])
 for width in [360,1280]:
  p=b.new_page(viewport=dict(width=width,height=870));p.set_default_timeout(4000)
  game=Story(routes=['blue','red','green'],landmarks=['pier','mill','orchard'],target=0)
  for line in LINES:game.advance(line);game.advance('rewind')
  code=encode(game)
  p.goto('http://127.0.0.1:8588/#wire='+code)
  p.wait_for_function("v=>document.querySelector('#code').textContent===v",arg=code)
  for action in ['rejectChange','acceptChange']:
   p.fill('#words','Red, no, I mean blue.');p.press('#words','Enter')
   p.wait_for_selector('#acceptChange')
   assert p.inner_text('#code')==code and 'Confirm blue' in p.inner_text('#acceptChange')
   assert p.evaluate("document.documentElement.scrollWidth<=innerWidth")
   if width==1280 and os.getenv('PROOF'):
    p.evaluate('window.scrollTo(0,0)');p.screenshot(path='Readback.png')
   p.click('#explain14')
   p.wait_for_function("document.querySelector('#reply').textContent.includes('Confirm blue')")
   assert p.inner_text('#code')==code and p.is_visible('#acceptChange')
   if os.getenv('CAPTURE_RC14'):p.locator('#console').screenshot(path='Focus-'+str(width)+'.png')
   p.click('#'+action);p.wait_for_selector('#readback',state='hidden')
   if action=='rejectChange':assert p.inner_text('#code')==code
  assert 'blue points lock' in p.inner_text('#reply')
  p.close()
  print(width,'pending choice, cancel and confirm passed')
