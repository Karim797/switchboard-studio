"""Exploratory second set. Measure action, not acting quality or transcription."""
import asyncio
from story import interpret
rows = [
('listen','carriage','Patch me through to your sister|Can you get me the girl in the last coach|Let me talk to Mae please'),
('listen','tower','I need the guy who runs the signals|Give me Ellis please|I need the signal cabin'),
('listen','ledger','I need to see the timetable|Put the station clerk through|Ring Iris for me'),
('listen','repeat','I missed what you just said|Could you run that by me again'),
('listen','hint','How do I play this|What next'),
('listen','talk','What is your sister called|Does Iris know the way|Is Ellis safe|Can we chat for a second|I changed my mind about restarting'),
('route','red','Send it down the red line|I pick red'),
('route','blue','Blue track please|Go with the blue route'),
('route','green','Open the green line|Let us take green'),
('route','talk','I am torn between green and blue|Are you sure about red|Maybe blue then|I have a green coat'),
('echo','drum','It is the drum|I think I heard a drum'),
('echo','bell','That was a bell|The bells'),
('echo','whistle','I believe it was the whistle|A whistle please'),
('echo','talk','Can we try the carriage again|Who rang the bell|Let me talk with the clerk|Forget the whistle|Please rewind the clock|Could the sound be a drum')]
async def main():
    hits=total=0
    for scene,expected,strings in rows:
        for text in strings.split('|'):
            action,_=await interpret(text,scene)
            if scene=='echo':
                action=dict(carriage='whistle',tower='bell',ledger='drum',rewind='stay').get(action,action)
            total+=1
            hits+=action==expected
            if action!=expected: print(text, expected, action)
    print(hits,total)
    if hits!=total:raise SystemExit(1)
if __name__=='__main__': asyncio.run(main())
