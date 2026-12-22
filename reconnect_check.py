import os
from playwright.sync_api import sync_playwright
with sync_playwright() as w:
 b=w.chromium.launch(executable_path=os.getenv('CHROME_BIN'),args=['--no-sandbox'])
 for width in [360,1280]:
  p=b.new_page(viewport=dict(width=width,height=880));p.set_default_timeout(5000)
  p.add_init_script("Object.defineProperty(window,'localStorage',{get(){throw Error('blocked')}})")
  p.goto('http://127.0.0.1:8588/')
  p.wait_for_selector('#pad button')
  p.click('[data-digit="1"]')
  p.wait_for_function("document.querySelector('#notes').textContent.includes('1/3')")
  ticket=p.inner_text('#code')
  for mode in ['solo','knock','pair']:
   if mode=='knock':p.click('#openKnock');p.wait_for_selector('#tapKey')
   if mode=='pair':p.click('#hostPair');p.wait_for_selector('#copyCode')
   if mode=='pair':
    p.click('#mask17')
    assert '[code hidden]' in p.inner_text('#reply') and p.is_hidden('#pairNumber')
    assert p.is_hidden('#copyCode') and p.is_hidden('#secondLine')
    p.click('#mask17')
    assert '[code hidden]' not in p.inner_text('#reply')
   p.evaluate('ws.close()')
   p.wait_for_selector('#retryLine')
   assert ticket in p.inner_text('#lostNote')
   assert p.locator('#cached15 p').count()==1
   if mode=='solo':
    if os.getenv('CAPTURE_RC15'):p.locator('#lostLine').screenshot(path='Final-'+str(width)+'.png')
    with p.expect_download() as download:p.click('#save15')
    text=download.value.path().read_text()
    assert ticket in text and 'May' in text and 'Ellis' not in text and 'Iris' not in text
   if mode=='solo' and width==1280 and os.getenv('PROOF'):p.screenshot(path='Reconnect.png')
   p.click('#retryLine')
   p.wait_for_selector('#lostLine',state='hidden')
   assert p.inner_text('#code')==ticket and 'restored' in p.inner_text('#tip')
   assert '1/3' in p.inner_text('#notes') and not p.is_visible('#duet')
  p.click('[data-digit="0"]')
  p.wait_for_function("t=>document.querySelector('#code').textContent!==t",arg=ticket)
  print(width,'solo, rhythm and paired disconnect recovery passed without storage')
 p=b.new_page();p.set_default_timeout(5000)
 p.goto('http://127.0.0.1:8588/')
 p.wait_for_selector('#pad button')
 p.click('[data-digit="2"]');p.wait_for_function("document.querySelector('#notes').textContent.includes('1/3')")
 ticket=p.inner_text('#code')
 p.reload();p.wait_for_selector('#resume')
 p.evaluate("ws.close()");p.click('#retryLine');p.wait_for_selector('#lostLine',state='hidden')
 assert p.evaluate("localStorage.getItem('blackwater.ticket.v1')")==ticket
 p.click('#resume');p.wait_for_function("t=>document.querySelector('#code').textContent===t",arg=ticket)
 print('Previous local save preserved before Continue')
