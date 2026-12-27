import json
from websockets.sync.client import connect
origin='https://voice-rc30-production.up.railway.app'
with connect(origin.replace('https','wss')+'/practice', origin=origin,open_timeout=25) as ws:
    first=json.loads(ws.recv(timeout=15))
    ws.send(json.dumps(dict(type='prompt',voicePrompt='help',last=True)))
    second=json.loads(ws.recv(timeout=15))
    assert first["reply"] and second["reply"] and first["reply"]!=second["reply"]
    print("Received greeting and distinct help reply over WSS.")
