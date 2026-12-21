"""Local loopback test only. Run a single local uvicorn worker on port 8135."""
import asyncio,json,time,statistics
from websockets.asyncio.client import connect

async def play():
    samples=[]
    async with connect('ws://127.0.0.1:8135/practice',origin='http://127.0.0.1:8135') as ws:
        await asyncio.wait_for(ws.recv(),3)
        for text in ['1077201008','Who are you','Repeat','Rewind','Call Ellis','Rewind','Call Iris','Rewind','I choose blue','Call May','I heard a whistle']:
            t=time.perf_counter()
            await ws.send(json.dumps(dict(type='prompt',voicePrompt=text,last=True)))
            frame=json.loads(await asyncio.wait_for(ws.recv(),3))
            samples.append((time.perf_counter()-t)*1000)
        assert frame['ending']=='The thirteenth chime' and not frame['mistakes']
    return samples
async def main():
    results=await asyncio.gather(*(play() for _ in range(20)))
    values=sum(results,[])
    print(len(results),len(values),statistics.median(values),statistics.quantiles(values,n=100)[94])
if __name__=='__main__': asyncio.run(main())
