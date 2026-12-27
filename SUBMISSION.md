# Devpost: https://twilio.devpost.com/  (Track 2: Voice-First NPC)
Deadline 25 January 2027 17:00 PT = 26 January 03:00 Cairo.

**Name:** The Last Switchboard
**Tagline:** A midnight train, three witnesses, and an operator who might be wrong.
## Inspiration
A phone call is a natural place for a mystery: you only have what you hear.
## What it does
You call a railway switchboard, question three witnesses, challenge a changed word and decide which switch to throw.
## How it was built / How it uses Twilio
The phone route generates TwiML for Twilio ConversationRelay. A signed webhook opens a one-time WebSocket to a Python engine that owns the facts and outcomes. The optional model path maps unrecognized speech to a fixed set of intents. Only the story engine can change the facts.
## Challenges
Keeping a character expressive without letting it invent the solution.
## Accomplishments
The deployed relay answered a signed synthetic session and rejected reuse of its one-time ticket. Browser practice runs separately. Carrier and live model validation remain outstanding.
## Lessons learned
A correct webhook signature does not prove the carrier can connect. We test signing and relay behavior separately.
## What's next
Testing with callers and tuning interruption handling.
## Built with
python, fastapi, websockets, twilio, conversationrelay
## Disclosures
Developed with AI coding assistants. The existing mystery engine was extended with signed preflight checks, protection against public practice mode using model credits, and a separate real-provider test.
## Required before submitting
Follow LIVE.md. Confirm real model routing, record a genuine call under three minutes, upload to public YouTube and provide a reachable phone number. Update the validation statement only after a successful call.
Code https://github.com/Karim797/switchboard-studio/tree/release/judge-review
Practice https://voice-rc30-production.up.railway.app/
Rules https://twilio.devpost.com/rules
