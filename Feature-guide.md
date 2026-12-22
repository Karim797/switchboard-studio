# The Last Switchboard

Can you save a train using only a phone call? Ask Ada to trace a track, hear which witness contradicts it and decide whether to pull the switch.

## Record the practice session

Select Hide codes for recording before capturing the browser window. It hides the return ticket, invite digits, transcript and sharing controls until you reveal them or reload. Keep audio, URLs, downloads and typed inputs out of the recording.

## Follow the witnesses

In solo browser practice, use Call May and Rewind. The guide offers the next unheard witness and opens route comparison once all three clues are in. You still decide which track to take.

## Keep your clues when the line drops

If the practice connection drops, save a text note with your last confirmed solo ticket and the witnesses you heard. Reconnect or use the ticket on another device. A pending correction, a shared room and an unfinished rhythm are excluded. Keep the recovery note private.

## Ask before committing

Correct a color or a sound, then ask “Why?” Ada checks the evidence and keeps the correction pending. Say “confirm” or “cancel” when ready. A disconnect discards the proposal.

## Two routes, one question

Ask “Compare red and blue” once all three witnesses have spoken and you have rewound. Ada traces both tracks and can reject both. In browser practice the evidence map highlights those two paths. Only a separate choice moves the switch.

## Why a phone

On a noisy line, a question can sound dangerously close to an instruction. In this railway mystery the caller needs to think aloud. Three witnesses each hold part of a route. A sound identifies a landmark and a ledger connects that landmark to a track.

## A decision you can hear

After calling all three lines and rewinding, ask “What if we take red?” Ada traces red back to the landmark and its sound. She compares that sound with May’s testimony and leaves the switch alone. An explicit color commits a choice. A correction such as “red, I mean blue” requires confirmation.

## Under the hood

Twilio ConversationRelay carries speech and keypad turns to a Python WebSocket service. Character dialogue uses local retrieval. A separate game engine handles evidence, route checks and outcomes. Route rehearsal reads the existing puzzle state. The practice browser displays the same response in the notebook.

## What we checked

Local tests cover 108 puzzle layouts, eight witness subsets and three candidate colors. They check the ticket before and after each rehearsal and guard against premature clues. Carrier latency and speech recognition require a separate live call.
