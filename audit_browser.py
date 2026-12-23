import os
from playwright.sync_api import sync_playwright
with sync_playwright() as w:
 b=w.chromium.launch(executable_path=os.getenv('CHROME_BIN'),args=['--no-sandbox'])
 for width,height in [(360,600),(768,900),(1366,900)]:
  p=b.new_page(viewport=dict(width=width,height=height))
  p.goto('http://127.0.0.1:8588/')
  p.evaluate("localStorage.setItem('blackwater.ticket.v1','1077201008')")
  p.reload();p.wait_for_selector('#resume')
  ticket=p.inner_text('#code')
  p.click('#audit26');p.wait_for_selector('#auditDialog26[open]')
  assert p.locator('#auditWorlds26 div').count()==6 and p.is_disabled('#auditConfirm26')
  assert 'Solvable' in p.inner_text('#risk28')
  risky=p.locator('#auditQuery26 option').evaluate_all("xs=>xs.find(x=>x.textContent.includes('1/5')).value")
  p.select_option('#auditQuery26',risky)
  assert 'Risk of running out' in p.inner_text('#risk28')
  assert p.locator('#auditWorlds26 div').count()==6
  for _ in range(3):
   if p.is_enabled('#auditConfirm26'):break
   old=p.locator('#auditWorlds26 div').count()
   p.click('#auditBest26')
   p.wait_for_function("n=>document.querySelectorAll('#auditWorlds26 div').length<n",arg=old)
  p.click('#hear27')
  p.wait_for_function("document.querySelector('#auditPrompt26').textContent.includes('Last check:')")
  p.keyboard.press('7')
  assert p.locator('#auditWorlds26 div').count()==1 and p.is_enabled('#auditConfirm26')
  p.click('#auditConfirm26')
  p.wait_for_function("document.querySelector('#auditPrompt26').textContent.includes('Repair verified')")
  p.click('#auditDone26')
  assert ticket==p.inner_text('#code') and p.is_visible('#resume')
  assert p.evaluate("localStorage.getItem('blackwater.ticket.v1')")=='1077201008'
  p.click('#audit26');p.wait_for_selector('#auditDialog26[open]');p.keyboard.press('Escape')
  p.wait_for_function("document.querySelector('#auditPrompt26').textContent.includes('Audit cancelled')")
  p.click('#auditDone26')
  assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
  print(width,'red flag audit and unchanged case passed')
  p.close()
