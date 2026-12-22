import os
from playwright.sync_api import sync_playwright
with sync_playwright() as w:
 b=w.chromium.launch(executable_path=os.getenv('CHROME_BIN'),args=['--no-sandbox'])
 for width in [360,768,1366]:
  p=b.new_page(viewport=dict(width=width,height=900))
  p.set_default_timeout(4500)
  p.goto('http://127.0.0.1:8588/')
  p.wait_for_timeout(350)
  if os.getenv('CAPTURE_RC12') and width==1366:p.screenshot(path='Studio.png')

  p.goto('http://127.0.0.1:8588/?try#case=silver-moon')
  p.wait_for_function("document.body.innerText.toLowerCase().includes('case silver moon')")
  p.click('#move16[data-move="1"]')
  p.click('#challenge23 summary')
  assert p.input_value('#link23')=='http://127.0.0.1:8588/#case=silver-moon'
  assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
  p.evaluate('localStorage.clear()')
  p.goto('http://127.0.0.1:8588/?fresh')
  p.click('#watch20 summary');p.click('#pin20')
  p.wait_for_selector('#board20 strong')
  assert '4 of 108' in p.inner_text('#board20')
  for i,k in enumerate('102030'):
   btn=p.locator('#move16[data-move="'+k+'"]')
   btn.wait_for()
   if i==1:
    p.click('#world19')
    p.click('#try19 button:first-child')
    p.wait_for_function("document.querySelector('#verdict19').textContent.includes('12 of 36')")
    if os.getenv('CAPTURE_RC19'):p.locator('#proof19').screenshot(path='Intelligence-'+str(width)+'.png')
    p.click('#world19')
   if i==1 and os.getenv('CAPTURE_RC16'):p.locator('#console').screenshot(path='Spotlight-'+str(width)+'.png')
   btn.click()
  p.wait_for_selector('#move16[data-move="compare"]')
  assert 'Waiting' not in p.inner_text('#board20')
  held=p.inner_text('#code')
  for name in ['May','Ellis','Iris']:
   p.click('#board20 button:text("Ask '+name+'")')
   p.wait_for_function("n=>document.querySelector('#board20 output')?.textContent.includes(n)",arg=name)
   assert held==p.inner_text('#code')
  if os.getenv('CAPTURE_RC21'):p.locator('#watch20').screenshot(path='Edge-'+str(width)+'.png')
  if os.getenv('CAPTURE_RC20'):p.locator('#watch20').screenshot(path='Demo20-'+str(width)+'.png')
  p.click('#clear20');p.wait_for_selector('#clear20',state='hidden')
  p.click('#move16[data-move="compare"]')
  assert p.evaluate("document.activeElement.closest('#pairs13')!==null")
  saved=p.inner_text('#code')
  p.click('#mask17')
  assert p.is_visible('#masked17') and p.is_hidden('#code') and p.is_hidden('#restore') and saved not in p.inner_text('body')
  if os.getenv('CAPTURE_RC17'):p.locator('#ticket17').screenshot(path='Display-'+str(width)+'.png')
  p.click('#mask17')
  assert p.is_visible('#code') and p.inner_text('#code')==saved
  for i in range(3):
   p.locator('#sounds18 button').nth(i).click()
   p.wait_for_function("i=>document.querySelectorAll('#sounds18 button')[i].getAttribute('aria-pressed')==='true'",arg=i)
   assert saved==p.inner_text('#code')
   if p.locator('#parallel18 div').count()==2 and os.getenv('CAPTURE_RC18'):p.locator('#atlas').screenshot(path='Flagship-'+str(width)+'.png')
  p.click('#pairs13 button:first-child')
  p.wait_for_function("document.querySelector('#dispatch13').textContent.includes('Blue passes')")
  assert saved==p.inner_text('#code') and p.locator('#atlas svg path').count()==3
  if os.getenv("CAPTURE_RC13"):p.locator('#atlas').screenshot(path='Feature-'+str(width)+'.png')
  for c in ['Red' ,'Blue','Green']:
   p.click('#signals button:text("'+c+'")')
   p.wait_for_function("c=>document.querySelector('#prediction').textContent.includes('The '+c+' track')",arg=c.lower())
   assert saved==p.inner_text('#code')
  assert p.is_enabled('[data-digit="4"]')
  if os.getenv("CAPTURE_RC12"):p.locator('#book').screenshot(path='Replay12-'+str(width)+'.png')
  assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
  print(width,'journey passed')
  p.close()
