# Local practice performance · 23 December 2026

Each run used a single local Uvicorn worker with twenty concurrent WebSocket practice sessions, eleven requests per session. Each script checks the ending and zero misses. Measurements cover request to JSON reply on loopback. They exclude voice capture, carrier, transcription and speech synthesis. They do not establish production capacity.

Run order was RC22, RC23, RC23, RC22 with a fresh server each time. Each launch included one discarded warmup followed by three measured runs of python local_load.py on port 8135. Each release therefore has 1,320 measured requests. Median of run medians fell from 13.54 to 8.56 ms. Median of run p95 values fell from 26.34 to 20.48 ms. A separate initial RC23 run had p95 of 57.73 ms, so budget for variation.

The raw paired series below contain median and p95 in milliseconds per run.
22 [[19.2247914999939, 27.004280749906684], [9.338490999994065, 34.363811550002765], [15.353090000019165, 25.667664050058647], [9.665224499997294, 12.929173950095674], [17.70587050003769, 37.06582919996322], [11.72347199997148, 16.217430800043076]] medians 13.54 26.34
23 [[8.20630200001915, 13.707071750059185], [8.909851500050081, 26.127164099978017], [6.129094000016266, 9.794958450038393], [10.38755850004236, 23.02096330001291], [12.364934999993693, 18.932171949990106], [7.740029500041601, 22.029024549959786]] medians 8.56 20.48
