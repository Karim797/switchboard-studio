"""Manually designed English regression cases. No audio or network."""
import asyncio, time, statistics
from story import interpret
cases = {
 "listen": {
 "carriage":"Can I speak to May|Put Mae through|Call the passenger|Reach the railway coach",
 "tower":"Can I speak to Ellis|Connect me to the signal box|Signalman please|May I speak to the tower",
 "ledger":"Talk to Iris|The night clerk please|Let me check the records|Show me the ledger",
 "hint":"What do I do next|Give me a hint|I'm stuck",
 "repeat":"Sorry I didn't catch that|Can you repeat the last clue|Say that again please",
 "talk":"Who is May|Why is the train missing|Where is my sister|Can I ask you a question|May or Ellis|Connect May and Iris|Never call the tower|Don't restart|What happens if I restart|Can I save May|Do you remember my voice|Are you scared"
 },
 "route":{
 "blue":"I choose the blue track|Switch to blue|Blue please","red":"Take the red line|Let's go with red","green":"Choose green|Set the points to green",
 "talk":"Blue and red|Could it be green|Is blue correct|Do you think it is red|Tell me about the green track|I don't want blue|Not red|Should I choose green"
 },
 "echo":{
 "whistle":"I heard a whistle|The first sound was a whistle|one","bell":"It was the bell|I remember hearing bells|two","drum":"May heard a drum|The sound was a drum|three",
 "stay":"Let Ada stay|Leave her here",
 "talk":"Call May|Connect the tower|Go back|Rewind|Talk to Iris|Is it a bell|Bell and drum|I don't know|Save Ada|What happens if I leave Ada|What did May hear|Was it a whistle"
 }}
# At the echo, compare the effective outcome, including legacy keypad aliases.
async def run(rounds=1):
    timings=[]; errors=[]; count=0
    for r in range(rounds):
        for stage,group in cases.items():
            for expected,phrases in group.items():
                for text in phrases.split('|'):
                    start=time.perf_counter_ns()
                    action,_=await interpret(text,stage+': guide','')
                    timings.append((time.perf_counter_ns()-start)/1e6)
                    if stage=='echo':
                        action=dict(carriage='whistle',tower='bell',ledger='drum',rewind='stay').get(action,action)
                    if r==0:
                        count+=1
                        if action!=expected: errors.append((stage,text,expected,action))
    print(count-len(errors), '/',count, 'p50/p95 ms',statistics.median(timings),statistics.quantiles(timings,n=100)[94])
    for error in errors: print(error)
    return errors
if __name__=='__main__': asyncio.run(run(50))
