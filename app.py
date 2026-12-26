from knock import Knock,PATTERNS,offsets,tone
from audit_signal import SignalAudit
from twin import Pair
from dispatch import false_signal,case_name,open_case,revision22, question21, watch20, watch_words20, pin20, consistent19, deduction19, alternate_call, route_board, compare_tracks, rehearsed_route, daily, resume_text, nudge, theory
import wire
import asyncio
import hmac
import re
from checkpoints import Checkpoints
import sqlite3, logging
import os
import secrets
import time
from pathlib import Path
from xml.etree import ElementTree as ET

from fastapi import FastAPI, Request, WebSocket, WebSocketDisconnect, HTTPException
from fastapi.responses import FileResponse, Response
from twilio.request_validator import RequestValidator
from memory import encode, decode, recap
from ai import assist
from story import SOUNDS, CAST, Story, OPENING, interpret, KEYS, crosscheck, casebook

app = FastAPI(docs_url=None, redoc_url=None)
domain = os.getenv("RAILWAY_PUBLIC_DOMAIN")
base = (os.getenv("PUBLIC_URL") or os.getenv("RENDER_EXTERNAL_URL") or (f"https://{domain}" if domain else "")).rstrip("/")
auth = os.getenv("TWILIO_AUTH_TOKEN", "")
tickets = {}
calls = Checkpoints(os.getenv("CHECKPOINT_DB") or ":memory:")
def saved(operation,*args):
    try:return operation(*args)
    except sqlite3.Error:
        logging.warning("Checkpoint unavailable. Use a return ticket.")
MEMORY_SECONDS = 86400
FIRST_HELP_SECONDS = 25
SESSION_SECONDS = 600

# A separate, optional sample. It never reads or writes the caller's case.
QUICK_INTRO = "Practice signal. May heard bell. I said drum. Which is false? Bell, one. Drum, two."
CALL_OPENING = ("May's train vanishes at midnight. Say quick test to catch my lie, or press one for May.")


def caller_key(number):
    if not re.fullmatch(r"\+[1-9][0-9]{6,14}", number):
        return None
    return hmac.digest(auth.encode(), ("station:" + number).encode(), "sha256")


def remember(key, game):
    if key is None:
        return
    saved(calls.put,key,encode(game),MEMORY_SECONDS)


def recall(key, now):
    if key is None:return None
    ticket=saved(calls.get,key,time.time()+(now-time.monotonic()))
    if ticket:
        try:return decode(ticket)
        except ValueError:saved(calls.forget,key)
    return None


@app.get("/knocks/{pattern}/{voice}.wav")
def audio_knock(pattern:str,voice:int):
    if pattern not in PATTERNS or voice not in (0,1):raise HTTPException(404)
    return Response(tone(pattern,voice),media_type="audio/wav",headers={"Cache-Control":"public,max-age=86400"})


@app.get("/health")
def health():
    try:
        calls.db.execute("SELECT 1 FROM saves LIMIT 1").fetchone()
    except sqlite3.Error:
        raise HTTPException(503,"Store unavailable")
    return {"status":"ok"}


@app.get("/")
def index():
    return FileResponse(Path(__file__).with_name("index.html"))


@app.post("/voice")
async def voice(request: Request):
    if not auth or not base.startswith("https://"):
        raise HTTPException(503, "Configure phone credentials")
    if not request.headers.get("x-twilio-signature"):raise HTTPException(403)
    data = await request.form()
    if not RequestValidator(auth).validate(base + "/voice", data, request.headers.get("x-twilio-signature","")):
        raise HTTPException(403)
    now = time.monotonic()
    for old in list(tickets):
        if tickets[old][0] < now:
            del tickets[old]
    token = secrets.token_urlsafe(32)
    key = caller_key(data.get("From", ""))
    previous = recall(key, now)
    tickets[token] = (now + 60, key, previous)
    root = ET.Element("Response")
    relay = ET.SubElement(ET.SubElement(root, "Connect"), "ConversationRelay",
                          url="wss://" + base[8:] + "/relay/" + token, dtmfDetection="true",
                          interruptible="any", reportInputDuringAgentSpeech="any", welcomeGreetingInterruptible="any",
                          hints="May, Ellis, Iris, Scarlet Garden, pier, mill, orchard, rewind, spot the lie, challenge Ellis, quick test, audit signal, best check, confirm repair, bell, drum",
                          language="en-US", ttsProvider="Google",
                          voice=CAST[""][3], welcomeGreeting=recap(previous) if previous else CALL_OPENING)
    for name, role, language, voice_name, _, _ in CAST.values():
        if language != "en-US":
            ET.SubElement(relay, "Language", code=language, ttsProvider="Google", voice=voice_name)
    return Response(ET.tostring(root), media_type="application/xml")


async def handle(ws, phone, key=None, previous=None):
    await ws.accept()
    game = previous or Story()
    task = None
    digits = None
    history = dict(last=(recap(game) if previous else (CALL_OPENING if phone else OPENING), ""), cut=None, level=0, stage=None)

    quiz=None
    quick_test=False
    quick_feedback=None
    audit=None
    audit_result=None
    previous22=None
    watched=None
    async def deliver(reply, line=""):
        history["last"]=(reply,line)
        name, role, language = CAST[line][:3]
        if phone:
            await ws.send_json({"type":"text", "token":reply, "lang":language, "last":True})
        else:
            phase=game.phase
            evidence=phase in ('listen','route') and game.signal is None
            frame=dict(quiz=quiz["claim"] if quiz else None,challenge=case_name(game) if game.signal is None and (game.clues or game.won) else None,watch=watch20(game.clues,watched) if evidence else None,worlds=len(consistent19(game.clues)) if evidence else None,routes=route_board(game),wire=wire.view(game), reply=reply, loop=game.loop, clues=game.clues, won=game.won,
                       plugged=game.plugged, phase=phase, speaker=name, role=role,
                       language=language, ticket=encode(game), proposed=pending_choice,
                       ending=game.ending, mistakes=game.mistakes)
            if quick_test or quick_feedback:frame.update(quickTest=quick_test,quickFeedback=quick_feedback)
            if audit or audit_result:frame["auditSignal"]=audit.view() if audit else audit_result
            await ws.send_json(frame)

    knock=Knock()
    pair=Pair()
    async def pair_reply(result):
        reply,line,options=result
        if not options:
            return await deliver(reply+" "+game.guide())
        target=pair.echo_target()
        echo=bool(pair.room and pair.room.get('echo'))
        if phone:
            if reply:
                await deliver(reply,line)
                if target:await ws.send_json({"type":"play","source":f"{base}/knocks/{target}/0.wav","interruptible":True,"preemptible":False})
        else:
            room=pair.room
            phase=room['stage'] if room and len(room['people'])==2 else -1
            labels={'7':'Repeat','0':'Leave'}
            if echo:labels['1']='Tap'
            elif pair.entry is not None:labels={'*':'Cancel'}
            elif len(options)>2 and phase in (0,1,2):
                for i,v in enumerate([['Whistle','Bell','Drum'],['Pier','Mill','Orchard'],['Red','Blue','Green']][phase],1):labels[str(i)]=v
            await ws.send_json(dict(pair=True,echo=echo,marks=offsets(target,0) if target else [],taps=len(pair.taps),step=phase,labels=labels,
                joinCode=room['code'] if room and phase==-1 else '',
                entered=len(pair.entry) if pair.entry is not None else None,
                remaining=int(room['until']-time.monotonic()) if room else None,
                reply=reply or "Digit entered.",speaker=CAST[line][0],language=CAST[line][2],options=options))
    async def updates():
        while True:
            try:
                await asyncio.wait_for(pair.changed.wait(),5)
            except asyncio.TimeoutError:
                if not pair.room or pair.live():continue
            pair.changed.clear()
            if pair.room:await pair_reply(pair.view())
    async def first_help():
        await asyncio.sleep(FIRST_HELP_SECONDS)
        if previous:
            await deliver("Still there? "+game.guide())
        else:
            await deliver("Can you hear me? Press one to speak to May. Or say secret knock to play by ear.")
    helper=asyncio.create_task(first_help()) if phone else None
    watcher=asyncio.create_task(updates())
    pending_choice=None
    async def respond(text, keypad,tap_at=None):
        nonlocal digits, game, key, pending_choice, watched, previous22, quiz, quick_test, quick_feedback, audit, audit_result
        command = text.lower().strip(" .!?")
        quick_feedback=None
        audit_result=None
        if audit:
            if phone and command in ("private mode","forget my number","forget my progress"):
                audit=None
                history['cut']=None
            else:
                if command in ('new audit','restart audit'):
                    audit=SignalAudit.fresh()
                    return await deliver(audit.opening())
                reply=audit.respond(command)
                if audit.status!='active':
                    audit_result=audit.view()
                    audit=None
                    history['cut']=None
                    reply+=' '+game.guide()
                return await deliver(reply)
        if quick_test and phone and command in ("private mode","forget my number","forget my progress"):
            quick_test=False
            history['cut']=None
        if quick_test:
            answer=re.sub(r"^(?:it is |it's |the )", "", command).removeprefix("the ")
            if answer in ('repeat','7','seven','finish that','quick test'):
                return await deliver(QUICK_INTRO)
            if answer in ('0','zero','cancel','stop','exit','leave','skip'):
                quick_test=False
                quick_feedback='cancelled'
                history['cut']=None
                return await deliver('Practice ended. Your case is unchanged. '+game.guide())
            if answer in ('2','two','drum','drums'):
                quick_test=False
                quick_feedback='correct'
                history['cut']=None
                return await deliver('You caught me. May heard bell. No switch moved. Say audit signal for a harder investigation. '+game.guide())
            if answer in ('1','one','bell','bells'):
                return await deliver('Bell matches May. Which word did I get wrong? '+QUICK_INTRO)
            return await deliver(QUICK_INTRO)
        if quiz:
            pick={'1':'sound','2':'place','3':'track','0':'cancel'}.get(command,command)
            pick=re.sub(r"^(?:it is |it's |the )","",pick).removeprefix('the ')
            if pick in ('cancel','stop','exit','leave','skip','zero'):
                quiz=None
                history['cut']=None
                return await deliver('Test cancelled. No switch moved. Choose a track.')
            pick={'one':'sound','two':'place','three':'track'}.get(pick,pick)
            # Only the exact words Ada spoke count. Never route a quiz answer.
            claim=quiz['claim'].split(', ')
            if pick in claim:
                pick=('sound','place','track')[claim.index(pick)]
            if pick==quiz['field']:
                message=f"You caught it. {quiz['witness']} gives us {quiz['real']}. No switch moved. Choose a track."
                quiz=None
                history['cut']=None
                return await deliver(message)
            intro='That part matches. ' if pick in ('sound','place','track') else ''
            return await deliver(intro+'One word is false. '+quiz['claim']+'. Name the false word or say sound, place or track. Zero cancels.')
        if not keypad and digits is None and pair.room is None and pair.entry is None and knock.mode=='idle' and game.phase in ('listen','route') and game.signal is None:
            if command in ('audit signal','red flag audit','start audit'):
                if pending_choice:return await deliver('Confirm '+pending_choice+' or cancel first.')
                audit=SignalAudit.fresh()
                history['cut']=None
                return await deliver(audit.opening())
            if command in ('quick test','practice signal','signal test'):
                if pending_choice:return await deliver('Confirm '+pending_choice+' or cancel before the test.')
                quick_test=True
                history['cut']=None
                return await deliver(QUICK_INTRO)
            if command in ('spot the lie','test me','catch the lie'):
                if pending_choice:return await deliver('Confirm '+pending_choice+' or cancel before the test.')
                quiz=false_signal(game.clues) if game.phase=='route' else None
                if not quiz:return await deliver('Hear all three witnesses and rewind first. Then say spot the lie.')
                history['cut']=None
                return await deliver('One word is false. '+quiz['claim']+'. Sound, one. Place, two. Track, three. Zero cancels.')
            revision=revision22(watched,command)
            if revision is not None or command in ('undo edit','undo correction'):
                reminder=f' Confirm {pending_choice} or cancel.' if pending_choice else ''
                if revision is None:
                    if not watched or not previous22:return await deliver('No edit to undo.'+reminder)
                    watched,previous22=previous22,None
                elif not watched:return await deliver('Pin a theory first. Say pin bell, mill, red.'+reminder)
                elif not revision:return await deliver('Change just one clue. Say change place to pier.'+reminder)
                elif watched!=revision:previous22,watched=watched,revision
                return await deliver('Theory only. '+', '.join(watched)+'. '+watch_words20(watch20(game.clues,watched))+reminder)
            interview=question21(game,watched,command)
            if interview:
                words,line=interview
                if pending_choice:words+=f' Confirm {pending_choice} or cancel.'
                return await deliver(words,line)
            proposal=pin20(command)
            if proposal is not None or command in ('check my prediction','my prediction','clear theory','unpin'):
                suffix=f' Still waiting. Confirm {pending_choice} or cancel.' if pending_choice else ''
                if command in ('clear theory','unpin'):
                    watched=None
                    return await deliver('Theory cleared. No switch moved.'+suffix)
                if proposal==():return await deliver('Give one sound, one place and one track. Say pin bell, mill, red.'+suffix)
                if proposal:watched,previous22=proposal,None
                prefix=('Watching '+', '.join(watched)+'. ') if watched else ''
                return await deliver(prefix+watch_words20(watch20(game.clues,watched))+suffix)
        proposed,pending_choice=pending_choice,None
        if proposed and not keypad:
            # Reviewing evidence must never execute or discard a pending correction.
            explanation=None
            if command in ('why','why that one','check that','check the evidence','explain that','are you sure','why this choice'):
                if game.phase=='route':
                    explanation=rehearsed_route(game,'what if '+proposed).partition('No switch moved.')[0].strip()
                else:
                    sound=SOUNDS[game.target]
                    explanation=f"May heard a {sound}. " + ("That matches." if sound==proposed else "That does not match.")
            elif command in ('repeat','say that again','finish that','seven'):
                explanation='Still waiting for your decision.'
            elif game.phase=='route':
                explanation=deduction19(game,command) or alternate_call(game,command) or compare_tracks(game,command) or rehearsed_route(game,command)
                if explanation:
                    explanation=explanation.partition('No switch moved.')[0].strip()
            if explanation:
                pending_choice=proposed
                return await deliver(f"{explanation} Nothing moved. Confirm {proposed}, or cancel.")
            if command=='confirm '+proposed:
                command='confirm' 
            if command in ('confirm','yes','yes please','yes confirm','correct'):
                text=command=proposed
            elif command in ('no','cancel','wait','no thanks'):
                return await deliver("Cancelled. Nothing moved. "+game.guide())
        if phone and command in ("private mode","forget my number","forget my progress"):
            if key is not None:
                try:calls.forget(key)
                except sqlite3.Error:
                    key=None
                    return await deliver("Saving paused. I could not clear the previous ticket. Try again on a new call.")
            key=None
            return await deliver("Automatic resume is off for this call. You can still press star for a ticket.")
        if digits is None and pair.room is None and pair.entry is None:
            result=knock.answer(command,tap_at)
            if result is not None:
                reply,line,clips=result
                if knock.mode=="idle":return await deliver(reply+" "+game.guide())
                if phone:
                    if reply:await deliver(reply,line)
                    for label,pattern,voice in clips:
                        if len(clips)>1:await deliver(label+".",line)
                        await ws.send_json({"type":"play","source":f"{base}/knocks/{pattern}/{voice}.wav","interruptible":True,"preemptible":False})
                else:
                    await ws.send_json(dict(beat=knock.mode,reply=reply,count=len(knock.taps),sounds=[dict(label=l,marks=offsets(p,v),pitch=v) for l,p,v in clips]))
                return
        if digits is None:
            twin=pair.command(command.replace(","," "),tap_at)
            if twin is not None:return await pair_reply(twin)
        if keypad and text == "#":
            digits = "" if digits is None else None
            return await deliver("Enter ten digits. Hash cancels." if digits is not None else "Cancelled. " + game.guide())
        if digits is not None:
            if not keypad or not re.fullmatch("[0-9]", text):
                return
            digits += text
            if len(digits) < 10:
                return
            command = digits
            digits = None
        command = " ".join(command.replace(",", " ").split())
        if command in ("finish that","go on","continue that","what were you saying","finish your sentence"):
            pending=history["cut"] or history["last"]
            history["cut"]=None
            return await deliver(*pending)
        if command in ('share case','challenge a friend','share my case') and game.signal is None:
            return await deliver('Tell a friend to say, play case '+case_name(game)+'. Same train, no clues. Can they save us without a miss?')
        if command.startswith(('play case','start case')) and game.signal is None:
            try:
                fresh=open_case(command[10:].strip())
            except ValueError:
                return await deliver('I missed the case name. Try play case silver moon. Your game is unchanged.')
            if (game.clues or game.won or watched) and not command.startswith('start case'):
                return await deliver('To replace this game say start case '+case_name(fresh)+'.')
            game=fresh
            watched=previous22=None
            history.update(cut=None,stage=None,level=0)
            remember(key,game)
            return await deliver('Case '+case_name(game)+'. One train, three witnesses. Can you save May without a miss? Say May or press one.')
        if command in ("daily mystery","today's mystery","daily challenge","start daily mystery"):
            if (game.clues or game.won) and command!="start daily mystery":
                return await deliver("Press star to save first. Say start daily mystery to replace this game.")
            game=daily();watched=None
            history.update(cut=None,stage=None)
            remember(key,game)
            return await deliver("Today's train. Every caller gets the same puzzle until midnight UTC. "+OPENING)
        if command in ("nudge","another hint","give me a nudge","help me out","one more hint"):
            stage=(game.phase,game.plugged,len(game.clues),game.loop)
            history["level"]=min(3,history["level"]+1) if history["stage"]==stage else 1
            history["stage"]=stage
            return await deliver(nudge(game,history["level"]))
        # Require an explicit readback before accepting a correction within one turn.
        if game.phase in ("route","echo") and not keypad and not game.signal:
            menu="red|green|blue" if game.phase=="route" else "whistle|bell|drum"
            tokens=" ".join(re.findall("[a-z]+",command))
            revised=re.fullmatch(rf"(?:(?:i choose|i heard|take|pick) )?(?:the |a )?({menu})(?: track)? (?:no |sorry )?(?:i mean|make that|correction|scratch that) (?:the |a )?({menu})(?: track)?",tokens)
            if revised and revised[1]!=revised[2]:
                pending_choice=revised[2]
                return await deliver(f"Change {revised[1]} to {pending_choice}? Say why, confirm or cancel.")
        comparison=deduction19(game,command) or alternate_call(game,command) or compare_tracks(game,command)
        if comparison:return await deliver(comparison)
        preview=rehearsed_route(game,command)
        if preview:return await deliver(preview)
        check=theory(game,command)
        if check:return await deliver(check)
        notes = casebook(game, command)
        if notes:
            return await deliver(notes)
        if command in ("say that slower", "slow down", "one at a time", "just the important part"):
            return await deliver(casebook(game, "my notes"))
        if command in ("*", "save", "save game", "ticket", "save my game"):
            code = encode(game)
            return await deliver("Your ticket. " + ", ".join(code) + ". Press hash to enter it on another call.")
        if re.fullmatch("[0-9]{10}", command):
            try:
                game = decode(command);watched=None
            except ValueError:
                return await deliver("That ticket didn't scan. Check all ten digits and try again.")
            history.update(cut=None,stage=None)
            remember(key, game)
            return await deliver(recap(game))
        if game.signal is not None:
            action, aside = wire.parse_wire(text), ""
            if action == "9":
                action = "restart"
            elif action == "restart" and command != "restart":
                action = "8"
        elif game.ending == wire.KEEPER and command in ("4","four","fourth line","open the fourth line"):
            action, aside = "wire", ""
        elif keypad:
            action, aside = KEYS.get(text, "hint"), ""
        else:
            fact = crosscheck(game, text)
            action, aside = ("talk", fact) if fact else await interpret(text, game.phase, game.plugged)
            if phone and not fact:action,aside=await assist(text,action,aside,game.phase.partition(':')[0],game.plugged)
        before=encode(game)
        old_clues=set(game.clues)
        reply = game.advance(action, aside)
        if action=='restart' or game.phase not in ('listen','route'):watched=None
        if watched and set(game.clues)-old_clues:
            reply+=' '+watch_words20(watch20(game.clues,watched))
        if before!=encode(game) or action=="restart":
            history.update(cut=None,stage=None)
        if action == "restart" and key is not None:
            saved(calls.forget,key)
        else:
            remember(key, game)
        if phone and game.won and game.signal is None and action not in ('repeat','talk'):
            reply+=' Challenge a friend. Tell them to say, play case '+case_name(game)+'.'
        if phone and game.phase=='route' and action=='rewind':
            reply+=' Or say spot the lie.'
        await deliver(reply, game.narrator or game.plugged)

    try:
        if not phone:
            await deliver(OPENING)
        async with asyncio.timeout(SESSION_SECONDS):
            while True:
                msg = await ws.receive_json()
                if not isinstance(msg,dict):continue
                kind = msg.get("type")
                if helper and kind in ("prompt","dtmf","interrupt"):
                    helper.cancel()
                    await asyncio.gather(helper,return_exceptions=True)
                    helper=None
                if kind == "prompt" and msg.get("last") is not True:
                    continue
                if kind not in ("prompt","dtmf","interrupt"):
                    continue
                if kind=="interrupt":
                    reply,line=history["last"]
                    spoken=msg.get("utteranceUntilInterrupt")
                    history["cut"]=(resume_text(reply,spoken if isinstance(spoken,str) else ""),line)
                if task:
                    task.cancel()
                    await asyncio.gather(task,return_exceptions=True)
                if kind != "interrupt":
                    text = str(msg.get("digit" if kind=="dtmf" else "voicePrompt",""))[:450].strip()
                    if kind == "dtmf" or not phone:
                        ms=msg.get("tapMs")
                        # Only local practice uses elapsed page time. Never trust this field on phone calls.
                        at=ms/1000 if not phone and type(ms) in (int,float) and 0<=ms<=1e12 else None
                        await respond(text, kind == "dtmf",at)
                    else:
                        task = asyncio.create_task(respond(text, False))
    except TimeoutError:
        await ws.close(code=1001,reason="Session ended")
    except WebSocketDisconnect:
        pass
    finally:
        if helper:
            helper.cancel()
            await asyncio.gather(helper,return_exceptions=True)
        watcher.cancel()
        pair.close()
        await asyncio.gather(watcher,return_exceptions=True)
        if task:
            task.cancel()
            await asyncio.gather(task, return_exceptions=True)


@app.websocket("/relay/{token}")
async def relay(ws: WebSocket, token: str):
    expires, key, previous = tickets.pop(token, (0, None, None))
    if expires < time.monotonic():
        return await ws.close(code=1008)
    await handle(ws, True, key, previous)


@app.websocket("/practice")
async def practice(ws: WebSocket):
    if base and ws.headers.get("origin") != base:
        return await ws.close(code=1008)
    await handle(ws, False)
