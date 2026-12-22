"""Exercise the exact recording dialogue without claiming a carrier call."""
from fastapi.testclient import TestClient
import app
frames=[]
with TestClient(app.app) as c,c.websocket_connect('/practice') as ws:
 ws.receive_json()
 for cmd in ['play case scarlet garden','pin bell mill green','May','rewind','Ellis','challenge Ellis','change place to pier','rewind','Iris','rewind','my prediction','spot the lie','sound','green','bell','share case']:
  ws.send_json(dict(type='prompt',voicePrompt=cmd,last=True))
  d=ws.receive_json()
  frames.append([cmd,d['reply'],d['ending']])
  print(cmd,d['phase'],d['reply'][:75])
  if cmd=='challenge Ellis':assert 'link breaks' in d['reply']
  if cmd=='my prediction':assert d['watch']['state']=='Proven'
  if cmd=='spot the lie':assert d['quiz']=='drum, pier, green'
  if cmd=='sound':assert d['phase']=='route' and d['watch']['state']=='Proven' and not d['quiz']
  if cmd=='bell':assert d['ending']=='The thirteenth chime' and not d['mistakes']
 assert 'scarlet garden' in d['reply']
 print('Scarlet Garden rehearsal passed')
