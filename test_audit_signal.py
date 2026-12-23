import itertools,math,unittest
from unittest.mock import patch
from audit_signal import SignalAudit,VALUES,LIMIT
from fastapi.testclient import TestClient
from twilio.request_validator import RequestValidator
from xml.etree import ElementTree as ET
import app

class AuditLogic(unittest.TestCase):
    def test_all_corruptions_and_information_gain(self):
        count=0;depth=[]
        for truth in itertools.product(*VALUES):
            for i,group in enumerate(VALUES):
                for false in group:
                    if false==truth[i]:continue
                    audit=SignalAudit(truth,truth[:i]+(false,)+truth[i+1:])
                    self.assertEqual(len(audit.candidates),6)
                    self.assertIn('Cannot confirm',audit.respond('confirm repair'))
                    while len(audit.candidates)>1:
                        best=audit.best();n=len(audit.candidates)
                        self.assertIsNotNone(best);self.assertEqual(best['yes']+best['no'],n)
                        balance=max(min(sum(c[j]==v for c in audit.candidates),n-sum(c[j]==v for c in audit.candidates)) for j,vs in enumerate(VALUES) for v in vs)
                        self.assertEqual(min(best['yes'],best['no']),balance)
                        audit.respond('best check')
                        self.assertIn(truth,audit.candidates)
                    self.assertLessEqual(len(audit.history),LIMIT)
                    self.assertEqual(audit.candidates,[truth])
                    self.assertIn('Repair verified',audit.respond('confirm repair'))
                    self.assertEqual(audit.status,'verified')
                    count+=1;depth.append(len(audit.history))
        self.assertEqual(count,162)
        self.assertEqual(max(depth),3)
        print('Signal audit:',count,'corruptions resolved; probe counts', {k:depth.count(k) for k in set(depth)})
    def test_replay_preserves_all_evidence(self):
        for truth in itertools.product(*VALUES):
            for i,values in enumerate(VALUES):
                for v in values:
                    if v==truth[i]:continue
                    a=SignalAudit(truth,truth[:i]+(v,)+truth[i+1:])
                    while not a.repair():
                        a.respond('best check')
                        before=a.view()
                        for command in ('7','repeat last','finish that','what did i miss'):
                            r=a.respond(command)
                            last=a.history[-1]
                            self.assertIn(last['value']+', '+('yes' if last['answer'] else 'no'),r)
                            self.assertEqual(a.view(),before)

    def test_preview_no_leak_and_risk(self):
        from audit_signal import depth28
        for claim in itertools.product(*VALUES):
            candidates=[r for r in itertools.product(*VALUES) if sum(x!=y for x,y in zip(r,claim))==1]
            views=[SignalAudit(t,claim).previews() for t in candidates]
            self.assertTrue(all(v==views[0] for v in views))
            self.assertEqual(depth28(tuple(candidates)),3)
            self.assertEqual(sum(o['safe'] for o in views[0].values()),3)
            for truth in candidates:
                a=SignalAudit(truth,claim)
                while not a.repair():
                    before=a.view()
                    self.assertIn('Within budget',a.respond('why'))
                    for v,item in a.previews().items():
                        self.assertEqual('Within budget' in a.respond('preview '+v),item['safe'])
                    self.assertEqual(before,a.view())
                    a.respond('best check')

    def test_budget_ambiguity_and_duplicate(self):
        a=SignalAudit(('bell','pier','green'),('drum','pier','green'))
        a.respond('check red');a.respond('check red')
        self.assertIn('No guaranteed solution left',a.respond('why'))
        self.assertEqual(len(a.history),1)
        a.respond('check blue');a.respond('check mill')
        self.assertGreater(len(a.candidates),1)
        self.assertIn('Cannot confirm',a.respond('confirm repair'))
        self.assertEqual(a.status,'active')

class AuditPaths(unittest.TestCase):
    def test_practice_ticket_and_pin_unchanged(self):
        with TestClient(app.app) as client,client.websocket_connect('/practice') as ws:
            ws.receive_json()
            def say(text,digit=False):
                ws.send_json({'type':'dtmf','digit':text} if digit else {'type':'prompt','voicePrompt':text,'last':True})
                return ws.receive_json()
            say('play case scarlet garden');held=say('pin bell mill green')
            for digit in (False,True):
                d=say('audit signal')
                self.assertEqual(len(d['auditSignal']['candidates']),6)
                self.assertEqual(d['ticket'],held['ticket'])
                for _ in range(3):
                    d=say('1' if digit else 'best check',digit)
                    self.assertEqual(d['ticket'],held['ticket'])
                    self.assertEqual(d['watch'],held['watch'])
                    if d['auditSignal']['repair']:break
                d=say('3' if digit else 'confirm repair',digit)
                self.assertEqual(d['auditSignal']['status'],'verified')
                self.assertEqual(d['ticket'],held['ticket'])
            d=say('May')
            self.assertIn('carriage',d['clues'])
    @patch.object(app,'base','https://example.test')
    @patch.object(app,'auth','offline-test')
    def test_phone_protocol(self):
        with TestClient(app.app) as client:
            form={'From':'+12025550199'}
            sig=RequestValidator(app.auth).compute_signature(app.base+'/voice',form)
            response=client.post('/voice',data=form,headers={'X-Twilio-Signature':sig})
            node=ET.fromstring(response.content).find('Connect/ConversationRelay')
            with client.websocket_connect(node.get('url').removeprefix('wss://example.test')) as ws:
                def say(text):
                    ws.send_json({'type':'prompt','voicePrompt':text,'last':True})
                    return ws.receive_json()['token']
                self.assertIn('Red flag audit',say('audit signal'))
                self.assertIn('ambiguous',say('confirm repair'))
                self.assertIn('Within budget',say('why'))
                for _ in range(3):
                    r=say('best check')
                    ws.send_json({'type':'interrupt','utteranceUntilInterrupt':'Archive'})
                    ws.send_json({'type':'prompt','last':False,'voicePrompt':'best check'})
                    replay=say('finish that')
                    self.assertIn(r.split('. ')[0].replace('Archive:', 'Last check:'),replay)
                    if 'One possible truth' in r:break
                self.assertIn('Repair verified',say('confirm repair'))
                self.assertIn('I hear',say('May'))
