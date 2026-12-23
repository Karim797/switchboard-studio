# Can you afford that question?

Choose **Find the false signal**, then preview another archive question. Say “preview bell”, “why”, or press 4 to hear the result on the voice path. The two bars show how many possibilities would survive yes and no. Only an actual check spends the budget.

![Local example](Field-Preview.png)

## Evaluation

The preview recursively minimizes the largest number of checks still needed after each possible answer. The search uses the public candidate set only. Each initial claim has nine useful questions. Three guarantee a solution in three checks with optimal follow-up. Six can require four. After a poor check the panel warns when every remaining choice is risky. An independent solver tested 13,203 question previews across reachable histories. All 162 cases still resolve with the recommended strategy. The new voice path was exercised through signed local WebSocket messages. Speech recognition, real callers and carrier timing remain untested.

## Reproduction

Run `python verify.py` with the project dependencies and CHROME_BIN pointing to Chromium. New browser checks cover 360, 768 and 1366 pixel widths.

## Measurements

At 360 px width the audit entry moved from y=192 to y=146. The entry still takes one click. In a paired loopback run, two single-worker servers alternated 24 measured rounds of 20 concurrent sessions × 11 prompts after two warmups. Each version received 5,280 ordinary mystery prompts. RC27 median / P95 was 5.71 / 14.87 ms. RC28 measured 6.60 / 17.06 ms. This run showed a slowdown. The ordinary path does not compute previews. A separate 220-request run concurrent with browser suites recorded 268.48 ms P95, illustrating load sensitivity. No real-time voice latency conclusion follows from these measurements.

The full local suite included 65 Python tests. The additional independent strategy test ran separately and passed.
