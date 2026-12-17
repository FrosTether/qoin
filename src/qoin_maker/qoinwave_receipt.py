"""QoinWave receipt studio. Offline synthetic audio only. No funds or mining."""
import argparse
from pathlib import Path
import secrets
import tempfile
from . import resonance as wave


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action", choices=("weave", "restore", "verify"), nargs="?", default="weave")
    cli.add_argument("path", nargs="?", type=Path)
    cli.add_argument("--block", help="64 hex characters, public test ID only")
    cli.add_argument("--height", type=int)
    cli.add_argument("--out", type=Path, default=Path.cwd() / "QoinWaves")
    args = cli.parse_args()
    try:
        if args.action == "restore":
            if not args.path or args.block is not None or args.height is not None:
                cli.error("restore needs only a .qlc file")
            with args.path.open("rb") as f:
                raw = f.read(49)
            block, height = wave.decode_qlc(raw)
        else:
            if args.action == "verify" and (not args.path or args.block is None or args.height is None):
                cli.error("verify WAV --block ID --height N")
            if args.action == "weave" and args.path:
                cli.error("use --out for the destination directory")
            block = bytes.fromhex(args.block) if args.block is not None else secrets.token_bytes(32)
            height = 1 if args.height is None else args.height
            raw = wave.encode_qlc(block, height)
        if args.action == "verify":
            with args.path.open("rb") as f:
                if not wave.verify_v3(f, block, height):
                    cli.error("WAV rejected")
            print("Exact waveform match. Chain membership unverified.")
            return
        args.out.mkdir(mode=0o700, parents=True, exist_ok=True)
        dest = Path(tempfile.mkdtemp(prefix=f"{height}-{block.hex()[:8]}-", dir=args.out))
        with (dest/"wave.wav").open("xb") as f:
            digest = wave.render_v3(f, raw)
        with (dest/"wave.wav").open("rb") as f:
            if not wave.verify_v3(f, block, height):
                raise ValueError("self check failed")
        (dest/"wave.qlc").write_bytes(raw)
        print(f"Verified offline audio. Zero QOIN.\n{dest}\nID {block.hex()} height {height}\nPCM SHA3-512 {digest}")
    except (ValueError, OSError) as e:
        cli.error(str(e))


if __name__ == "__main__":
    main()
