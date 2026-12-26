"""Verify signed TwiML without initiating a call. Token is never logged."""
import os,sys,getpass
from urllib.parse import urlsplit
from xml.etree import ElementTree as ET
import httpx
from twilio.request_validator import RequestValidator

def check(base,token,client):
    url=base.rstrip('/')+'/voice'
    target=urlsplit(url)
    if not token or target.scheme!='https' or not target.hostname or target.username or target.path!='/voice' or target.query or target.fragment:
        raise ValueError('Use an HTTPS origin and a nonempty token')
    data={'CallSid':'CA'+'0'*32,'From':'+15550000000'}
    unsigned=client.post(url,data=data)
    if unsigned.status_code not in (401,403):
        raise ValueError(f'unsigned status {unsigned.status_code}, expected 401 or 403')
    sig=RequestValidator(token).compute_signature(url,data)
    res=client.post(url,data=data,headers={'X-Twilio-Signature':sig})
    if res.status_code!=200:raise ValueError(f'signed status {res.status_code}')
    root=ET.fromstring(res.content)
    node=root.find('./Connect/ConversationRelay')
    if root.tag!='Response' or node is None or not node.get('url','').startswith('wss://'+target.netloc+'/relay/') or not node.get('welcomeGreeting'):
        raise ValueError('invalid relay route or greeting')
    return unsigned.status_code,res.status_code

if __name__=='__main__':
    try:
        with httpx.Client(timeout=90,follow_redirects=False) as client:
            print('Unsigned, signed and TwiML structure OK:',check(sys.argv[1],os.getenv('TWILIO_AUTH_TOKEN') or getpass.getpass('Twilio token: '),client))
    except (httpx.HTTPError,ValueError,ET.ParseError) as exc:
        sys.exit('Preflight failed: '+str(exc))
