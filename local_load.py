"""Loopback only. Start a single local Uvicorn worker (default port 8135)."""
import argparse,asyncio,json,time,statistics
from websockets.asyncio.client import connect

async def play(port=8135,quick=False):
    samples=[]
    async with connect(f'ws://127.0.0.1:{port}/practice',origin=f'http://127.0.0.1:{port}') as ws:
        start=json.loads(await asyncio.wait_for(ws.recv(),3))
        commands=['quick test','drum'] if quick else ['1077201008','Who are you','Repeat','Rewind','Call Ellis','Rewind','Call Iris','Rewind','I choose blue','Call May','I heard a whistle']
        for text in commands:
            t=time.perf_counter()
            await ws.send(json.dumps(dict(type='prompt',voicePrompt=text,last=True)))
            frame=json.loads(await asyncio.wait_for(ws.recv(),3))
            samples.append((time.perf_counter()-t)*1000)
        if quick:
            assert frame['quickFeedback']=='correct' and frame['ticket']==start['ticket']
        else:
            assert frame['ending']=='The thirteenth chime' and not frame['mistakes']
    return samples

async def main(port=8135,quick=False):
    results=await asyncio.gather(*(play(port,quick) for _ in range(20)))
    values=sum(results,[])
    print(len(results),len(values),statistics.median(values),statistics.quantiles(values,n=100)[94])

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--port',type=int,default=8135)
    parser.add_argument('--quick',action='store_true')
    args=parser.parse_args()
    asyncio.run(main(args.port,args.quick))
