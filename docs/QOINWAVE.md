# QoinWave receipt v3

Run `bin/qoinwave` from this checkout with Python 3.11+. A unique folder
under QoinWaves contains wave.wav and wave.qlc. Use
`bin/qoinwave restore path/to/wave.qlc` to render a fresh copy.
For an external public identity run
`bin/qoinwave verify path/to/wave.wav --height 1 --block HEX_ID`.
The web studio performs the same generation locally. No miner, account,
wallet, network connection or playback is needed for local generation.

QLC2 is a new synthetic-only recipe. It does not read QLC1 or compress
general music, signatures or transactions. Bytes 0–3 are ASCII QLC2,
4–11 are uint64 LE height, 12–43 are the 32-byte public block ID in display
order and 44–47 are little-endian IEEE CRC32 over the first 44 bytes.
Reject any other length, magic or checksum. No extensions. Nodes already
holding a validated height and ID need zero extra audio bytes on chain.

SHAKE256 of ASCII FINUX-QOIN-WAVE-v1 followed immediately by the first 44
bytes produces 136 bytes. Discard values above 251. Use the first 20 remaining
values modulo 9 to index 174, 285, 396, 417, 528, 639, 741, 852, 963 Hz.
Fail on insufficient values. Ten consecutive L/R pairs last 30 seconds each.
PCM_S16LE stereo at 48000 frames/s, left first. For each channel and
zero-based frame i within a second use floor(i × Hz × 1024 / 48000) mod 1024
as index into SINE in resonance.py. The fixed 257-entry Omega quarter table
mirrors around 256 and negates in the second half. Peak magnitude 8192 before
framing. No floating point, resampling, dither or device profile inputs.

For the first 1152 frames replace bit zero of the left sample with each
recipe bit repeated three consecutive times, byte order as stored, low bit
first. Majority vote recovers one corrupted bit per triple in this digital
header. This is not an acoustic modem. Accept only the exact 44-byte RIFF
header and 57,600,000 PCM bytes with no trailing data. Compare all bytes to
regeneration from an independently trusted block ID and height. A corrected
header never excuses modified PCM. CRC and SHA3-512 over raw PCM detect
errors but confer no authenticity. Chain authentication requires an external
validated node. Never infer block validity, payments or identity from music.

SoundCloud receives a file only through a deliberate user share or upload.
The public track player loads on demand. The stream is transcoded and must
never enter the verification path. A public upload can associate a profile
with the embedded test ID. Preserve the original recipe privately.

Use --name username.qoin.me to label both local outputs. The handle is a
filename only. It is not a verified account, key derivation input or payment
address. Never attach a keyring or a recovery secret to audio, a profile URL
or an upload. Use Android Keystore for local profile encryption.

The website currently uses deliberate file sharing, SoundCloud's own upload
page and the public player. site/soundcloud-server.mjs is a mock-tested
server adapter, excluded from the deployed bundle. Before enabling it,
register an HTTPS callback, store the client secret only on the server,
use one-time per-user session storage with atomic state consumption,
authenticate requests, protect against CSRF, limit rate and size, verify the
canonical WAV, and prompt separately for each upload. Default to private.
Private tracks cannot be used with the public URL player. Publishing is a
separate decision on SoundCloud. No tokens may enter the wallet or logs.

SoundCloud public-key announcements are deliberately opt-in. The public
descriptor pairs the chosen handle, SHA-256 of an ML-DSA-65 SPKI DER public
key, the QLC2 recipe in hex and Base64 of the public DER. The browser accepts
only a single public PEM with the fixed algorithm header and length. This
checks framing only. It does not verify control, certify the profile, prove
ownership of a block, or bind a payment address. Verify the fingerprint
independently. Publishing the recipe reveals the ID, height and exact audio.
Never substitute a keyring, spend key or recovery material for this descriptor.

## Qoin.me listening edition

Create a new, unfunded local preview with
`bin/qoin-genesis username --carrier 963`. Its random public ID, height zero
and chosen carrier reproduce the same audio in the studio or the installed
CLI. Use Open profile on the site, or Import public profile then Save local
profile in My.Qoin. The profile is public metadata, not a seed or address.
There is no name reservation, founder balance, activation or spend key.
The Android-only approval demo needs a strong biometric and a device key
for each zero-value test. Loss or change of enrollment may invalidate that
test key. A profile import cannot restore a key or bypass authentication.

QLC3 stores ASCII QLC3, the same height and ID fields, one zero-based
carrier index in the existing nine-tone order, then CRC32 over those 45
bytes. Total 49 bytes. Triplicate framing uses 1176 left samples. Preserve
the QLC2 renderer unchanged. Both formats produce 300 seconds of stereo
signed little-endian PCM at 48000 Hz. Never accept audio as authorization.

Left is the chosen carrier. Right adds 400, 1111 and 783 hundredths of a
hertz in three successive 100-second sections. Each section contains
whole cycles and restarts at phase zero. For frame n within a section
and frequency F in hundredths of a hertz, use floor(n F 262144 / 4800000)
mod 262144. The upper ten bits select the sine sample and the low eight
linearly interpolate toward the next sample, rounding down. Apply a linear
gain of i / 48000 in the first second and (47999 - i) / 48000 in the last,
round down, then embed the recipe. Beat names describe the frequency
differences only. The output has no demonstrated medical use.
