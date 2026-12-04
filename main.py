#!/usr/bin/env python3
"""
Copy entry.png to the output directory specified by MAKEFUN_OUTPUT_DIR (default /output).
Uses only Python standard library.
"""
import os
import shutil

SRC = os.path.join(os.path.dirname(__file__), 'entry.png')
OUTDIR = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')
OUT = os.path.join(OUTDIR, 'entry.png')

os.makedirs(OUTDIR, exist_ok=True)
# Read and write in binary to ensure identical bytes on repeated runs
with open(SRC, 'rb') as f:
    data = f.read()
with open(OUT, 'wb') as f:
    f.write(data)

print(f'Copied {SRC} -> {OUT} ({len(data)} bytes)')
