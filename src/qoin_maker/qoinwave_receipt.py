"""QoinWave receipt studio. Offline synthetic audio only. No funds or mining."""
import argparse
import re
from pathlib import Path
import secrets
import tempfile
from . import resonance as wave


def label(value):
    name = value.lower().strip().removesuffix(".qoin.me")
    if not re.fullmatch(r"[a-z0-9](?:[a-z0-9-]{0,30}[a-z0-9])?", name):
        raise argparse.ArgumentTypeError("invalid public handle")
    return name + ".qoin.me"


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action", choices=("weave", "restore", "verify"), nargs="?", default="weave")
    cli.add_argument("path", nargs="?", type=Path)
    cli.add_argument("--block", help="64 hex characters, public test ID only")
    cli.add_argument("--height", type=int)
    cli.add_argument("--out", type=Path, default=Path.cwd() / "QoinWaves")
    cli.add_argument("--name", type=label, help="public username or username.qoin.me")
    cli.add_argument("--carrier", type=int, choices=wave.TONES)
    args = cli.parse_args()
    carrier = args.carrier
    stem = args.name or "wave"
    try:
        if args.action == "restore":
            if carrier is not None or not args.path or args.block is not None or args.height is not None:
                cli.error("restore needs only a .qlc file")
            with args.path.open("rb") as f:
                raw = f.read(50)
            if raw.startswith(b"QLC3"):
                block, height, carrier = wave.listening_fields(raw)
            else:
                block, height = wave.decode_qlc(raw)
        else:
            if args.action == "verify" and (not args.path or args.block is None or args.height is None):
                cli.error("verify WAV --block ID --height N")
            if args.action == "weave" and args.path:
                cli.error("use --out for the destination directory")
            block = bytes.fromhex(args.block) if args.block is not None else secrets.token_bytes(32)
            height = 1 if args.height is None else args.height
            raw = (wave.listening_recipe(block, height, carrier) if carrier
                   else wave.encode_qlc(block, height))
        def matches(f):
            return wave.verify_listening(f, raw) if carrier else wave.verify_v3(f, block, height)
        if args.action == "verify":
            with args.path.open("rb") as f:
                if not matches(f):
                    cli.error("WAV rejected")
            print("Exact waveform match. Chain membership unverified.")
            return
        args.out.mkdir(mode=0o700, parents=True, exist_ok=True)
        dest = Path(tempfile.mkdtemp(prefix=f"{height}-{block.hex()[:8]}-", dir=args.out))
        with (dest/f"{stem}.wav").open("xb") as f:
            digest = wave.render_listening(f, raw) if carrier else wave.render_v3(f, raw)
        with (dest/f"{stem}.wav").open("rb") as f:
            if not matches(f):
                raise ValueError("self check failed")
        (dest/f"{stem}.qlc").write_bytes(raw)
        print(f"Verified offline audio. Zero QOIN.\n{dest}\nID {block.hex()} height {height}\nPCM SHA3-512 {digest}")
    except (ValueError, OSError) as e:
        cli.error(str(e))


if __name__ == "__main__":
    main()
