# The Last Switchboard · Twin Lines

## RC19 · Could it be red?

Ask Ada “Could it be red?” after talking to May. Twelve of the 36 remaining stories still fit. Ask again after hearing Ellis and Iris. Ada can now prove or rule out the claim, without moving the switch.

The engine enumerates 108 possible stories and filters on testimony already heard. It checks joint sound, location and track claims. Counts describe consistency, not odds. Use simple English questions with one positive claim, such as “Could it be a bell at the mill?” or “What can we prove?” The parser supports a limited vocabulary. Local tests cover all 108 stories and eight subsets of evidence.

![Decision example](Intelligence-360.png)

## Another night

After all three witnesses, ask Ada “What if May heard a bell instead?” She follows the alternative sound through the tower and the ledger, then repeats the real chain. The ticket stays intact.

[Design, evidence and limits](Design.md)

![Example](Flagship-360.png)

## Record the practice session

Select Hide codes for recording before capturing the browser window. It hides the return ticket, invite digits, transcript and sharing controls until you reveal them or reload. Keep audio, URLs, downloads and typed inputs out of the recording.

![RC17 example](Display-360.png)

## Follow the witnesses

In solo browser practice, use Call May and Rewind. The guide offers the next unheard witness and opens route comparison once all three clues are in. You still decide which track to take.

![RC16 example](Spotlight-360.png)

## Keep your clues when the line drops

If the practice connection drops, save a text note with your last confirmed solo ticket and the witnesses you heard. Reconnect or use the ticket on another device. A pending correction, a shared room and an unfinished rhythm are excluded. Keep the recovery note private.

![RC15 example](Final-360.png)

## Ask before committing

Correct a color or a sound, then ask “Why?” Ada checks the evidence and keeps the correction pending. Say “confirm” or “cancel” when ready. A disconnect discards the proposal.

![RC14 review](Focus-360.png)

## Two routes, one question

Ask “Compare red and blue” once all three witnesses have spoken and you have rewound. Ada traces both tracks and can reject both. In browser practice the evidence map highlights those two paths. Only a separate choice moves the switch.

![RC13 feature](Feature-1366.png)

## Quick start

Can you save a train using only a phone call? Ask Ada to trace a track, hear which witness contradicts it and decide whether to pull the switch.

[Submission draft](Devpost.md) · [Demo outline](Recording.md)

![Interactive review](Replay12-1366.png)

Open How to play for the three-step guide. Close it to return to the same call.

![RC12 desktop view](Studio.png)

Older recordings and screenshots below show earlier builds. Record a new live demonstration for submission.

Run the practice server and open two browser sessions. Choose Echo lines, share an invite, then exchange short and long gaps. For solo play, call May, rewind and gather evidence from Ellis and Iris.

Two callers are separated by fog. They can still send a rhythm through a railway switchboard. One invents five taps and the other echoes the gaps at a different speed. If the echo is wrong, May identifies the first gap to try again. The second player then creates the return signal.

In the solo mystery, three witnesses connect a sound to a landmark and a track. Ada can read back a corrected choice and wait for confirmation. A local retrieval model handles character dialogue. Rules govern story progression. Twilio ConversationRelay carries speech and keypad events over WebSockets. The practice browser can reconnect with its last acknowledged solo ticket without replaying a pending choice.

## Recovery behavior

Browser recovery requires the page to stay open and connectivity to return. It restores the latest confirmed solo ticket. A shared room, unfinished rhythm and pending choice are not resumed. Phone service, recognition accuracy and live timing require testing with an eligible Twilio account.

![Recovery capture](Reconnect.png)

## Reproduce the local checks

Use Python 3.12 with the included requirements.txt. Stop other copies of the app first. From the extracted folder run the following in a virtual environment.

    python -m pip install -r requirements.txt
    python -m pip install playwright
    python -m playwright install chromium
    python verify.py

The runner starts disposable local servers, exits on failure and closes its servers afterwards. CHROME_BIN optionally selects a Chromium executable.

40 unit tests. All 108 daily layouts exercised through the practice socket with cancellation, confirmation and a second corrected sound. Browser rhythm input now uses local tap times, including a test where all messages arrive together. Phone timing still uses arrival times.

The 108 layouts test story transitions on input text. Recognition over a live carrier remains unmeasured. Use real phones to check recognition, call latency and media playback.

See Verification.txt for selected test output. The included MP4 clips are earlier local rehearsals.

## Guided tour

A caller changes their mind mid-sentence. Ada reads back the proposed change and waits. One explicit confirmation commits the choice. Cancel keeps the current puzzle intact.

At the route choice, say “Red, no, I mean blue.” Check the ticket before and after canceling. Repeat the correction and confirm it. For the final sound, try “Bell, make that drum.” The readback accepts specific English correction phrases within a single final transcript. Any unrelated command clears the pending choice.

![RC9 browser capture](Readback.png)

Two callers lose the sound of each other’s voices. Can they find each other by rhythm alone? In Echo Lines, a player invents a knock and the second sends it back at their own tempo. May pinpoints the first mismatched gap. The roles then reverse.

Choose Echo lines. Share the invite or select Try both roles to open a second tab. On a phone say “echo lines”, then have the other caller say “join line” and enter the six digits. Tap 1 five times with mixed gaps or say “short long short short”. Repeat on the other line. Try a wrong gap first. Use 7 to hear the pattern again or unlock sound on a new browser tab. Create a return pattern, echo it and press 0 to leave. Use one server replica.

![Browser preview](Echo.png)

Teach May a knock. Then listen for it through three different train windows. The last tap finishes recording the rhythm. Only the next answer picks a window.

Say “secret knock”. Press 1 five times, leaving short, short, long, short gaps. Wait for your rhythm and three replies. Say “I choose window two” or another choice. Press 7 to replay before answering. Use 0 to return to the station. If there is no initial input, the phone offers one hint after 25 seconds.

![Browser preview](FiveTaps.png)

## Secret Knock

A stranded passenger knows a rhythm you invent. Three windows answer at a different speed and pitch. Can you pick hers?

Open Secret Knock in solo play. Tap five times with a mix of short and long pauses. On a call say “secret knock”, then press 1 five times or say “short short long short”. Choose 1, 2 or 3. Press 7 to replay.

The server fits two duration clusters to four gaps, rejects ambiguous timing and generates two alternatives that differ in at least two positions. Only the pattern is needed to synthesize the knocks. The 14 patterns are a puzzle, unsuitable for authentication.

Run python -m unittest test_knock and, with the practice server on 8588 and Playwright Chromium installed, python knock_check.py. Local checks covered 1,400 synthetic timing variations with ±10% jitter, 28 audio variants and a simulated relay. Verify media access over public HTTPS and real keypad timing before recording. Signature.mp4 uses synthesized audio over an edited browser demonstration.

Preview.mp4 shows the broader experience.

## Overview

It is 11:59 at Blackwater. Two callers, three witnesses and one train. Play alone or pass a clue between two separate calls.

## Local practice
Use Python 3.12. On Windows open a terminal in this folder and run the following commands. Substitute python3 for py on Linux.

    py -m venv .venv
    .venv\Scripts\python -m pip install -r requirements.txt
    .venv\Scripts\python -m uvicorn app:app --port 8588 --no-access-log

Open http://127.0.0.1:8588/ in two independent browser profiles. Host on one line. Paste the copied invitation in the other profile or use Join with code. The six-digit room is separate from a ten-digit solo return ticket. A localhost invite works on the same computer. On separate devices use a public HTTPS origin. Speech recognition depends on browser support and may use the browser provider. Text and keypad also work.

## Solve the mystery
One caller sends May's sound. The second matches it to Ellis's landmark. The first uses the landmark in Iris's ledger to choose the color. Use the label, its number, or speak one answer. Press 7 to repeat and 0 to leave. Share a code only with a friend. The first person to enter it claims the guest slot. Connections are limited to ten minutes. Rooms last up to eight minutes, close on disconnect, and require the same process. An app restart ends a duet.

Solo players can say “daily mystery”, “my notes”, “nudge”, “finish that” or “who are you?”. Visit 1, 2 and 3 with 0 between calls. Press 0 after Iris and select a track. Remember May's sound for the ending. See FOURTH-LINE.md for the bonus chapter.

## Phone and deployment
Use the Dockerfile with one process and one replica. Configure PUBLIC_URL with the external HTTPS origin, or use RAILWAY_PUBLIC_DOMAIN. Set TWILIO_AUTH_TOKEN privately. Enable ConversationRelay on an eligible Twilio account. Set the number's incoming voice webhook to HTTPS POST /voice. Health check is GET /health. Never commit credentials. The system makes no outbound calls. Verify basic audio, interruption, two simultaneous inbound calls, DTMF, hangup and redial with a real number before publishing it.

## Storage
Outside Docker, SQLite defaults to memory. Set CHECKPOINT_DB to a writable file outside the website for persistence. Docker uses /data/games.sqlite3. Mount a writable persistent volume at /data for user 10001 if deploying. Only keyed caller digests, tickets and expiry are stored. Up to 4096 entries, with expired records purged on subsequent store access or startup. Automatic redial lasts 24 hours of inactivity. Shared caller IDs share progress. Say “private mode” to delete this number’s checkpoint and stop automatic saving for the current call. Press 9 in solo to restart. Temporary rooms and one-use relay tokens remain in memory. No audio or transcript is saved by the application database. Browser solo tickets use local storage. Twilio processes speech separately.

## Checks
Use python -m unittest after installing requirements. For the separate browser scripts install playwright and its Chromium browser, then run browser_check.py, pair_browser.py and invite_browser.py with the server on 8588. CHROME_BIN can select a local executable. For load checks launch a single worker on 8135 and run local_load.py. Test with a disposable database. The phone pipeline uses local TF-IDF retrieval and authored rules. The duet uses a fixed cooperative puzzle. No live carrier test has been completed.

Preview.mp4 is a silent local browser rehearsal with edited timing. Devpost.md is the English draft. Recording.md gives the final demo plan.
