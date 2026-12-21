from playwright.sync_api import sync_playwright
import os
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.getenv('CHROME_BIN'),args=['--no-sandbox'])
 for w in [360,1280]:
  p=b.new_page(viewport={'width':w,'height':820})
  p.set_default_timeout(3500)
  p.goto('http://127.0.0.1:8588/')
  p.wait_for_function("document.querySelector('#code').textContent.length===10")
  before=p.inner_text('#code')
  p.click('#openKnock')
  if w==360:
   for pause in (0,210,210,660,210):
    p.wait_for_timeout(pause)
    p.click('#tapKey')
  else:p.click('#tryKey')
  p.wait_for_selector('#choose button')
  groups=p.locator('#signals b').evaluate_all('a=>a.map(t=>t.getAttribute("aria-label"))')
  assert len(groups)==4 and len(set(groups))==3
  j=groups[1:].index(groups[0])
  p.locator('#choose button').nth((j+1)%3).click()
  p.wait_for_function("document.querySelector('#knockText').textContent.includes('empty')")
  p.locator('#choose button').nth(j).click()
  p.wait_for_function("document.querySelector('#knockHeading').textContent.includes('home')")
  assert p.evaluate("document.querySelector('#knockBox').scrollWidth<=document.querySelector('#knockBox').clientWidth")
  p.click('#leaveKnock')
  p.wait_for_selector('#knockBox',state='hidden')
  assert p.inner_text('#code')==before
  print('Knock challenge and restore',w,'pass')
