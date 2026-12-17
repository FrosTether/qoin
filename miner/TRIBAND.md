# QoinWeaver Tri-Band — proposal, not activated consensus

All hardware profiles run the same consensus PoW candidate (RandomWOW) and
submit ordinary independently verifiable hashes. Audio is optional metadata,
not an alternative work proof, a difficulty multiplier or a payout entitlement.
Users explicitly opt in; no hidden, remote or automatic mining.

| Profile | Scheduler label | Suggested initial resource settings |
|---|---:|---|
| Delta | 4.0 Hz | one worker, 10–20% duty cycle, light mode if supported |
| Theta | 7.83 Hz | 1–4 workers, 25–50% duty cycle, charging and thermal checks |
| Alpha | 11.11 Hz | cache-aware worker count, 50–100% duty cycle if safe |

These are local performance presets, not authenticated hardware classes.
RandomWOW light mode requires at least 256 MiB of shared cache plus OS and
worker overhead; fast mode needs over 2 GiB. Never promise all IoT devices
can mine. Raspberry Pi and Linux ARM are candidates; stock Roku is a
playback/monitoring client, not a native WOWRig target. Small devices may
verify signed receipts or relay public data; no automatic reward for that
activity. Optional pool mining credits independently verified work with
variable share targets, not self-reported power or hardware class.

Thermal/resource policy overrides every band. No root, MSR writes, forced
overclock, mining on battery by default or automatic resume after overheating.
Explicit user start/stop; respect foreground and platform restrictions.
Benchmark throughput, power at wall and accepted shares per joule; do not
assume frequency itself changes electrical efficiency.

The labels 4, 7.83 and 11.11 Hz are scheduler profiles only. They never
select a canonical tone, modify difficulty, create a work proof or change
payouts. See [receipt v3](../docs/QOINWAVE.md).
