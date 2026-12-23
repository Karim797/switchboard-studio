# Recover a lost clue

A caller can miss an answer while speaking over it. Previously the repeat command restarted the introduction without the last archive result. Recovery now reads the last completed evidence record and leaves every candidate and check unchanged. The keyboard shortcut also respects the manual query selector.

During **Investigate a corrupted signal**, interrupt the archive after a check. Say “What did I miss?”, “finish that”, or press 7. Ada reads back the last answer, its effect on the possible truths and the next available action. The same evidence and remaining checks survive. Press 2 for the complete claim.

## Design references

[Twilio judging criteria](https://twilio.devpost.com/rules) emphasize interruption handling and a complete live call. [Twilio’s interruption guide](https://www.twilio.com/en-us/blog/insights/ai-voice-agent-interruption-handling) describes the gap between generated and heard speech.

## Recording cue

Open mid-investigation. Cut off the archive answer. “Wait, what did I miss?” Let Ada recover the exact clue with the same checks remaining. Show the counter before and after. Label local practice clearly. A future live-call take requires separate permission.

## Validation and limits

The offline signed protocol test interrupts an archive answer, sends a partial prompt, then requests recovery. Four replay commands are checked at every best-check step for all 162 synthetic corruptions. Local browser practice uses the replay button and keypad. The game uses a local TF-IDF dialogue model and rule-based evidence logic. No live carrier, STT or TTS test. Run `python verify.py` with the project dependencies and CHROME_BIN set to the local Chromium executable.

## Local performance

Two alternating single-worker loopback servers ran local_load.play with 20 simultaneous sessions, 11 prompts per session and 24 measured rounds after two warmups per version. RC26 median / P95 was 5.50 / 18.64 ms, RC27 was 4.97 / 15.10 ms across 5,280 requests each. This is the ordinary mystery path. Some browser tests overlapped startup. The earlier RC26 run on a different session measured 10.75 ms P95. Treat the variation as environment-sensitive. These timings exclude voice processing.
