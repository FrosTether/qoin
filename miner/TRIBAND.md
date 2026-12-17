# QoinWeaver Tri-Band — proposal, not activated consensus

All hardware profiles run the same consensus PoW candidate (RandomWOW) and
submit ordinary independently verifiable hashes. Audio is optional metadata,
not an alternative work proof, a difficulty multiplier or a payout entitlement.
Users explicitly opt in; no hidden, remote or automatic mining.

| Profile | Left pulse | Suggested initial resource settings |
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

## Stereo receipt v2 (proposed)
Keep v1 receipt compatibility. After a block is independently accepted,
derive a public domain-separated SHAKE256 stream from network ID, canonical
block ID and height. Use rejection sampling of bytes below 252 for nine
equally likely frequency indices (174, 285, 396, 417, 528, 639, 741, 852,
963 Hz). Proposed 30-second segments across a 300-second WAV. Actual output
is deterministic pseudorandom data, not quantum random entropy. Optional
physical QRNG is not required and must not affect consensus or trust.

Right channel: selected audible sine tone. Left playback channel: audible
carrier amplitude-modulated by selected 4/7.83/11.11 Hz pulse; a literal
4 Hz waveform is infrasound and ordinary speakers cannot reproduce it well.
If a true binaural beat is desired, left audible carrier equals right
frequency minus the desired difference; that is a separate playback mode.

Keep the canonical public block receipt independent of user-selected device
profile (use fixed reference pulse or a separately tagged rendering).
Hash versioned canonical PCM with full block identity. Use a specified
integer sine lookup table and fixed-point phase accumulator for exact
cross-platform reproduction. Do not include a hash derived from a final
block ID in that same block; optional prior-block commitments avoid cycles.
Playback and WAV generation must never be required for node validation.
No new cryptographic security claim follows from sine waves or frequencies.

No implementation of these profiles or stereo v2 is asserted by this
document. Native RandomWOW integration, private PQ spending and independent
audits remain launch gates.
