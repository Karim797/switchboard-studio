# Competition candidate · 23 December 2026

## Why this upgrade

Before this change, the lie mechanic required listening to all three witnesses and rewinding. The new optional sample gives a fresh caller a complete challenge in two prompt turns: ask for a quick test, then identify the false word. It is a separate sample, never a shortcut into the actual mystery. The subsequent Scarlet Garden case still requires all evidence and a route choice.

Fresh phone greeting (17 words): “May's train vanishes at midnight. Say quick test to catch my lie, or press one for May.” The prompt is a short spoken exchange. Actual duration depends on the carrier, voices and editing. No live call was made.

## Local test evidence

- `python verify.py` checks the complete repository suite, including the signed TwiML and ConversationRelay WebSocket simulations, return tickets, all 108 public layouts, duets, echo, browser recovery, and mobile/desktop journeys.
- Quick signal tests check retries, speech/keypad answers, cancellation and preservation of ticket, evidence, pinned theory, route phase and mistakes; signed offline phone test includes a partial speech event, interruption, saved progress, and private mode.
- Browser test checks 360×600, 768×900 and 1366×900 practice layouts and preservation of an existing local save.
- `python rehearsal.py` traverses Scarlet Garden to The thirteenth chime.

## Local performance

Versus review commit `13e2d9cefbcaa252581fa6d40217f0bd5818bb14`. Two persistent single-worker loopback Uvicorn servers on separate ports, two warmups per version, alternating release order. Twenty concurrent practice sessions, eleven requests per session, unit of measurement is elapsed WebSocket request to JSON receipt. 24 measured runs per version, 5,280 requests each. Values are medians of run metrics.

| Metric (ms) | Previous | Candidate |
| --- | ---: | ---: |
| P50 | 4.99 | 4.90 |
| P95 | 10.03 | 9.04 |
| Maximum run P95 | 18.94 | 15.52 |

Quick signal path: 12 runs, 20 sessions × 2 requests, 480 requests. Median P50 3.60 ms, median P95 12.34 ms. Earlier sequential-launch comparisons were noisy (e.g. candidate P95 14.49 ms vs previous 10.67 ms), so this is not a production SLA or guaranteed improvement. Under concurrent full-suite testing latencies were higher. All sessions reached the expected ending or sample result without touching their saved case.

An isolated public-case-name microbenchmark compared 10 repeated batches of 10,800 identical lookups, alternating release order. Median 10.91 ms → 3.10 ms, after precomputing the permutation indices; all 108 names remained identical. This measures the lookup function, not total voice latency.

Repeat the load checks with a local server and `python local_load.py` (or `--port 8136 --quick`). No carrier, transcription, synthesis, microphone or paid service was tested. For the recording, use the actual phone interaction once authorized and use the practice sample only if clearly labeled.
