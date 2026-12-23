# RC26 · Active evidence interrogation

## The problem
A single correct/incorrect practice question is easy to guess. In Red Flag Audit exactly one of three claims is wrong, but the system does not tell the caller which. Six candidate truths are consistent with this assumption. An independent archive answers yes/no probes; the policy maximizes expected reduction in Shannon entropy over the remaining candidates. Each informative query consumes one of three checks. Confirmation is blocked unless one candidate remains. Repeated/uninformative queries do not spend a check. A report, explicit cancel, DTMF alternatives, and case/ticket isolation are supported.

## Local evidence (23 December 2026)
- Exhaustively checked all 162 combinations of three claimed fields and a single alternate truth: 54 resolved in two informative checks and 108 in three. No failures under the best-check policy.
- 63 Python tests passed, including local signed ConversationRelay WebSocket simulation, practice ticket preservation, duplicate queries and ambiguous verification. Full `verify.py` exited 0; new browser journey at 360×600, 768×900, and 1366×900.
- Paired loopback test: 24 measured runs per version, 20 sessions × 11 prompts per run, 5,280 requests per version, alternated separate single-worker servers after warmups. RC25 median/P95 5.00/10.10 ms; RC26 5.42/10.75 ms. The existing path was slightly slower in this run; largest individual run P95 38.60/59.44 ms respectively. Not a latency improvement claim.
- New audit only: 240 sessions and 1,121 local requests; median 4.47 ms, P95 10.85 ms. All sessions completed and saved tickets remained intact.

## Reproduce and interpret
Run `python verify.py` with the existing local dependencies and Chromium. `python -m unittest test_audit_signal` checks the search policy and protocol. The 162 cases exhaust the explicitly defined synthetic search space, not real speech. Loopback timings exclude STT, TTS, carrier, internet, and external model inference. No real calls, paid services, or public deployment were used.

## First ten seconds
Start with the real audit panel from a recorded practice run. “Six possible truths. Three checks. Which signal is corrupt?” Show the first yes/no split, then cut to the completed unique truth and confirmation. Transition into the real mystery; label the audit as an independent synthetic sample. Record the real voice interaction separately when permitted; do not pass simulated audio off as a carrier test.

![Local audit after its first informative check](Advanced-Preview.png)
