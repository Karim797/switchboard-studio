# The Last Switchboard · Twin Lines

[Play in your browser](https://voice-rc30-production.up.railway.app/) · [Phone setup](LIVE.md) · [Verification](TEST_REPORT.md) · [Submission guide](SUBMISSION.md)

Choose **Catch Ada lying** and listen for the changed sound. Browser practice does not need a key. The phone track still needs a real Twilio number and provider validation.


## Can you afford that question?

Choose **Find the false signal**, then preview another archive question. Say “preview bell”, “why”, or press 4 to hear the result on the voice path. The two bars show how many possibilities would survive yes and no. Only an actual check spends the budget.

[Evaluation and limitations](Evaluation.md)

![Local demonstration](Field-Preview.png)

## Recover a lost clue

During **Investigate a corrupted signal**, interrupt the archive after a check. Say “What did I miss?”, “finish that”, or press 7. Ada reads back the last answer, its effect on the possible truths and the next available action. The same evidence and remaining checks survive. Press 2 for the complete claim.

[Research and test scope](Field-Review.md)

## Red Flag Audit · active evidence interrogation

One of three archived claims is corrupt. **Investigate a corrupted signal** starts with six possible truths and only three informative archive checks. The operator recommends the question with maximum expected information gain, eliminates inconsistent worlds, and requires a unique explanation before repair. Say “audit signal”, “best check”, “check pier”, “report”, or “confirm repair” in the local voice protocol. This independent sample leaves the real case and saved ticket intact.

[RC26 measurements, tests and limitations](Advanced-Upgrade.md).

![RC26 local feature preview](Advanced-Preview.png)

## Catch Ada's lie in one exchange

A fresh phone greeting invites a **quick test**. May heard bell. Ada says drum. Answer “drum” or press 2; Ada confirms the evidence before returning you to the same case. On the practice screen choose **Catch Ada lying · quick test**. The sample is separate from the mystery, preserves pinned theories and tickets, and is cancellable. Then play Scarlet Garden and challenge the full three-witness readback.

[Competition candidate tests and measurements](Competition-Upgrade.md).

![Local practice quick-signal challenge](Competition-Preview.png)

## Can you catch the operator lying?

Listen to all three witnesses and rewind. Say “Spot the lie”. Ada changes one word in her summary. Say the exact false word, **sound**, **place** or **track**, or press 1, 2 or 3. Zero cancels. You can challenge her without risking the switch. The call keeps your pinned theory. The optional quiz ends on cancellation, success or disconnect.

## One mystery, two words

Say “Play case Scarlet Garden” to start a fresh puzzle. Ask “Share case” for a two-word invitation. A friend can call and solve the same mystery with no inherited clues. Practice also offers a fresh puzzle link after the first witness. The 108 public names identify layouts only. They are not private save codes. Use “Start case Scarlet Garden” to explicitly replace progress. Run python rehearsal.py to check the recording sequence and python case_benchmark.py for a local lookup comparison.

## Fix one word mid-call

Say “Pin bell, mill, red”, then “Change place to pier”. The sound and track stay pinned. Say “Undo edit” to restore the last version. An ambiguous edit asks for clarification. These commands never throw the switch.

## Which witness breaks your theory?

After hearing Ellis, say “Challenge Ellis” or choose **Ask Ellis**. He compares just your sound and place with his own testimony. May checks the sound and Iris checks the track for the proposed place. A witness you have yet to hear cannot supply a shortcut. Keep the prediction pinned until you decide what to change.

![Which witness breaks your theory?](Edge-360.png)

A midnight train is about to vanish. Give Ada your prediction before she hears the witnesses. Each statement changes what she can prove. The final switch is yours.

## Run locally

Use Python 3.12 from the project folder.

```sh
python -m pip install -r requirements.txt
python -m uvicorn app:app --port 8588 --no-access-log
```

Open [the local app](http://127.0.0.1:8588/).

## A theory on the line

Open **Pin a prediction** or say “Pin bell, mill, red.” Call May, Ellis and Iris using 1, 2 and 3, pressing 0 between calls. Ask “My prediction” after a witness. Pin a revision or say “Clear theory.” Only an explicit track choice should move the switch.

![Example on a narrow screen](Demo20-360.png)

## How it works

The theory stores a sound, place and track for one call. Each witness tests one constraint. The solver filters the 108 possible worlds using heard testimony and reports the smallest number of fields that would need changing. Two conflicting links can share one wrong field. Pinned guesses never change the return ticket and do not survive reconnection. The grammar supports one positive claim with three named fields. Character dialogue uses local retrieval. The full-evidence test checks 2,916 story and prediction pairs.

## Verification

See [local test results](Verification.txt) and [setup, deployment and other modes](Reference.md). Run `python verify.py` with the documented dependencies installed.

Verify an actual Twilio call, interruption and keypad transfer on a live line. Use a public licensed repository when authorized and provide the project phone number to judges. Browser practice is a separate test.

[Design notes](Design.md) · [Demo outline](Recording.md) · [Project description](Devpost.md)
