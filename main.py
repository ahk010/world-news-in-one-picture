#!/usr/bin/env python3
"""
Simple entry copier and verifier for entry.png
- argparse: --src, --out-dir, --verify
- verifies PNG magic, IHDR width/height == 1024, filesize <= 2MB
- copies file to out-dir (preserving filename)
"""
import argparse
import os
import sys
import struct
import shutil

PNG_SIG = b"\x89PNG\r\n\x1a\n"
MAX_BYTES = 2 * 1024 * 1024  # 2 MiB


def parse_args():
    default_src = os.path.join(os.path.dirname(__file__), 'entry.png')
    env_out = os.environ.get('MAKEFUN_OUTPUT_DIR')
    default_out = env_out if env_out else '/output'
    p = argparse.ArgumentParser()
    p.add_argument('--src', default=default_src, help='Source PNG path (default: repo root entry.png)')
    p.add_argument('--out-dir', default=default_out, help='Output directory (default: $MAKEFUN_OUTPUT_DIR or /output)')
    p.add_argument('--verify', action='store_true', help='Only verify, do not copy')
    return p.parse_args()


def fail(msg):
    print('ERROR:', msg)
    sys.exit(1)


def verify_png(path):
    # return (width, height, size_bytes) or raise ValueError
    try:
        st = os.stat(path)
    except FileNotFoundError:
        raise ValueError(f'file not found: {path}')
    size = st.st_size
    if size > MAX_BYTES:
        raise ValueError(f'file too large: {size} bytes > {MAX_BYTES} bytes')
    with open(path, 'rb') as f:
        sig = f.read(8)
        if sig != PNG_SIG:
            raise ValueError('not a PNG (bad magic)')
        # read next chunk header
        hdr = f.read(8)
        if len(hdr) < 8:
            raise ValueError('truncated PNG (no IHDR)')
        length, ctype = struct.unpack('>I4s', hdr)
        if ctype != b'IHDR':
            # Some PNGs might have a leading chunk that's not IHDR, but spec requires IHDR first.
            raise ValueError(f'first chunk is not IHDR: {ctype!r}')
        if length != 13:
            raise ValueError(f'IHDR length unexpected: {length}')
        data = f.read(length)
        if len(data) != 13:
            raise ValueError('truncated IHDR data')
        w, h = struct.unpack('>II', data[0:8])
        if w != 1024 or h != 1024:
            raise ValueError(f'bad dimensions: {w}x{h} (expected 1024x1024)')
    return w, h, size


def main():
    args = parse_args()
    src = args.src
    out_dir = args.out_dir
    # Verification
    try:
        w, h, size = verify_png(src)
    except ValueError as e:
        fail(str(e))

    # If only verifying, print and exit success
    if args.verify:
        print(f'OK: {src} is a PNG {w}x{h}, {size} bytes')
        return

    # Ensure out dir
    os.makedirs(out_dir, exist_ok=True)
    dest = os.path.join(out_dir, os.path.basename(src))
    try:
        shutil.copy2(src, dest)
    except Exception as e:
        fail(f'failed to copy to {dest}: {e}')
    print(f'Copied {src} -> {dest} ({size} bytes)')


if __name__ == '__main__':
    main()
