from knock import quantize, PATTERNS
"""Two private lines share puzzle choices, never speech or caller identity."""
import asyncio, secrets, time, re
from story import Story, SOUNDS, PLACES, COLORS

rooms={}
class Pair:
    def __init__(self):
        self.room=None
        self.guest=False
        self.taps=[]
        self.entry=None
        self.tries=0
        self.changed=asyncio.Event()
    def close(self):
        r=self.room
        if r and rooms.get(r['code']) is r:
            rooms.pop(r['code'])
            for player in r['people']:
                if player is not self:player.changed.set()
        self.room=None
        self.taps=[]
        self.entry=None
        self.changed.clear()
    def live(self):
        r=self.room
        return r and rooms.get(r['code']) is r and time.monotonic()<r['until']
    def echo_target(self):
        r=self.room
        if r and r.get('echo') and r['stage'] in (1,3) and self.guest==(r['stage']==1):
            return r['pattern']
    def echo_view(self):
        i=self.room['stage']
        if i==4:return ("Both signals matched. May heard you through the fog. We're home. Zero returns to solo.",'carriage',['7','0'])
        if self.guest!=(i in (1,2)):
            return ("Your partner has the line. Wait for the signal. Zero leaves.",'', ['7','0'])
        keys=['1','7','0']
        if i in (0,2):
            return (("Good match. Your turn now. " if i else "The fog cut the voices. ")+"Invent five taps on one. Mix short and long gaps. Or say short, long, short, short.",'tower',keys)
        return ("Echo these five taps on one, at your own speed. Seven repeats. Or say the four gaps.",'carriage',keys)
    def echo_command(self,cmd,tap_at=None):
        r=self.room;i=r['stage']
        message,line,keys=self.echo_view()
        if '1' not in keys:return message,line,keys
        if cmd in ('1','tap','one'):
            t=time.monotonic() if tap_at is None else tap_at
            if self.taps and not 0<t-self.taps[-1]<=2.5:self.taps=[]
            self.taps.append(t)
            if len(self.taps)<5:return '',line,keys
            p=quantize(self.taps)
        else:
            self.taps=[]
            parts=cmd.split()
            if len(parts)!=4 or any(x not in ('short','long') for x in parts):return message,line,keys
            p=''.join(x[0] for x in parts)
        self.taps=[]
        if p not in PATTERNS:return 'Mix clearly short and long gaps. Try again.',line,keys
        if i in (1,3) and p!=r['pattern']:
            j=next(j for j in range(4) if p[j]!=r['pattern'][j])
            return 'Listen to gap '+str(j+1)+' again. Then repeat all five taps.',line,keys
        r['pattern']=p if i in (0,2) else None
        r['stage']+=1
        r['people'][int(not self.guest)].changed.set()
        return self.echo_view()
    def view(self):
        if self.entry is not None:
            return ('Enter the six digits. Star cancels. '+str(len(self.entry))+' entered.','',list('0123456789*'))
        if not self.live():
            self.close()
            return ('The other line closed or timed out. Back to your solo train.','',[])
        r=self.room
        g=r['story']
        if len(r['people'])==1:
            return ('Your twin line code is '+', '.join(r['code'])+'. Have a friend say join line and enter it. Stay connected. Zero leaves.','',['7','0'])
        if r.get('echo'):return self.echo_view()
        stage=r['stage']
        if stage==3:return ('Two hands, one train. We both made it home. Press zero to return to your solo ticket.','carriage',['7','0'])
        if self.guest!=(stage==1):
            return ('Signal pending. Your partner has the next clue. Seven checks the line. Zero leaves.','',['7','0'])
        line=['carriage','tower','ledger'][stage]
        start=['Send the sound. ', 'Your partner sent '+SOUNDS[g.target]+'. Send its landmark. ', 'The tower sent '+g.landmarks[g.target]+'. Set the route. '][stage]
        return (start+g.evidence()[line]+' '+', '.join(f'{v} {i+1}' for i,v in enumerate([SOUNDS,PLACES,COLORS][stage]))+'.',line,['1','2','3','7','0'])
    def command(self,cmd,tap_at=None):
        if self.entry is not None:
            if cmd in ('*','cancel','leave line'):self.close();return ('Back to solo.','',[])
            nums=''.join(dict(zip('zero one two three four five six seven eight nine'.split(),'0123456789')).get(x,x) for x in cmd.split())
            if not re.fullmatch('[0-9]{1,6}',nums):return self.view()
            self.entry+=nums
            if len(self.entry)<6:return ('','',list('0123456789*'))
            r=rooms.get(self.entry)
            self.entry=None
            if not r or len(r['people'])!=1 or time.monotonic()>=r['until']:
                self.tries+=1
                return ('That line is unavailable. Ask for the current code.','',[])
            self.room=r;self.guest=True
            r['people'].append(self);r['people'][0].changed.set()
            return self.view()
        if not self.room:
            if cmd in ('echo lines','echo line','twin lines','open twin lines','two players','host line'):
                for key,r in list(rooms.items()):
                    if time.monotonic()>=r['until']:r['people'][0].close()
                if len(rooms)>=256:return ('All twin lines are busy. Try again later.','',[])
                code=str(100000+secrets.randbelow(900000))
                while code in rooms:code=str(100000+secrets.randbelow(900000))
                self.guest=False
                self.room=rooms[code]=dict(echo=cmd.startswith('echo'),story=Story(),people=[self],code=code,until=time.monotonic()+480,stage=0)
                return self.view()
            if cmd in ('join line','join twin lines'):
                if self.tries>=5:return ('Too many attempts. Reconnect for a new line.','',[])
                self.entry=''
                return self.view()
            return None
        if cmd in ('0','leave line','leave','exit','zero'):
            self.close();return ('Twin lines closed. Your solo ticket is unchanged.','',[])
        if not self.live():return self.view()
        r=self.room;g=r['story'];i=r['stage']
        if len(r['people'])==2 and r.get('echo'):return self.echo_command(cmd,tap_at)
        if i==3 or len(r['people'])<2 or self.guest!=(i==1):return self.view()
        labels=[SOUNDS,PLACES,COLORS][i]
        choice=next((j for j,v in enumerate(labels) if cmd in (v,str(j+1),['one','two','three'][j],'send '+v)),None)
        if choice is None:return self.view()
        if labels[choice]!=[SOUNDS[g.target],g.landmarks[g.target],g.solution][i]:
            msg,line,keys=self.view()
            return ('The signal bounced. Listen again. '+msg,line,keys)
        r['stage']+=1;r['people'][int(not self.guest)].changed.set()
        return self.view()
