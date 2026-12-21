from playwright.sync_api import sync_playwright
import os,re
def run():
 with sync_playwright() as pw:
  b=pw.chromium.launch(executable_path=os.getenv('CHROME_BIN'),args=['--no-sandbox'])
  host,guest=[b.new_page(viewport={'width':w,'height':930}) for w in (1280,390)]
  for p in (host,guest):
   p.set_default_timeout(3000)
   p.goto('http://127.0.0.1:8588')
   p.wait_for_function("document.querySelector('#code').textContent.length==10")
  ticket=host.inner_text('#code')
  def wait(p,s):
   p.wait_for_function("s=>document.querySelector('#reply').textContent.includes(s)",arg=s)
   assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
   return p.inner_text('#reply')
  host.click('#hostPair')
  code=''.join(re.findall(r'\d',wait(host,'line code').split('.')[0]))
  assert len(code)==6
  guest.click('#joinPair')
  wait(guest,'six digits')
  for k in code:guest.click('[data-digit="'+k+'"]')
  m=wait(host,'Send the sound')
  assert not host.is_visible("#partners") and not guest.is_visible("#restore")
  sound=re.search(r'hear a (\w+)',m)[1]
  def say(p,msg):p.fill('#words',msg);p.press('#words','Enter')
  say(host,sound)
  t=wait(guest,'Send its landmark')
  place=re.search(sound+' at the (\\w+)',t)[1]
  say(guest,place)
  r=wait(host,'Set the route')
  color=re.search(place+' takes (\\w+)',r)[1]
  say(host,color)
  for p in (guest,host):wait(p,'made it home')
  guest.click('[data-digit="0"]')
  wait(host,'other line closed')
  assert host.inner_text('#code')==ticket
  assert host.is_visible("#partners") and host.is_visible("#restore")
  print('Two contexts completed Twin Lines and recovered solo ticket')
if __name__=='__main__':run()
