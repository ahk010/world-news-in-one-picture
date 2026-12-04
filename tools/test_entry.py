#!/usr/bin/env python3
"""Repository entry tests
Only uses Python standard library.
Runs a set of checks and prints PASS/FAIL per test.
Exits 0 if all pass, else exits 1.
"""
import os
import sys
import struct
import py_compile
import subprocess

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
ENTRY_PNG = os.path.join(ROOT, 'entry.png')
README = os.path.join(ROOT, 'README.md')
LICENSE = os.path.join(ROOT, 'LICENSE')
MAIN_PY = os.path.join(ROOT, 'main.py')
COMPOSE = os.path.join(ROOT, 'tools', 'compose.py')

MAX_BYTES = 2 * 1024 * 1024
PNG_SIG = b"\x89PNG\r\n\x1a\n"

results = []

def say(ok, name, reason=''):
    status = 'PASS' if ok else 'FAIL'
    print(f'{status}: {name}' + (f' -- {reason}' if reason else ''))
    results.append(ok)

# Test 1: entry.png exists, magic, IHDR 1024x1024, size <= 2MB
name = 'entry.png validity'
try:
    if not os.path.exists(ENTRY_PNG):
        say(False, name, 'file missing')
    else:
        st = os.stat(ENTRY_PNG)
        if st.st_size > MAX_BYTES:
            say(False, name, f'too large: {st.st_size} bytes')
        else:
            with open(ENTRY_PNG, 'rb') as f:
                sig = f.read(8)
                if sig != PNG_SIG:
                    say(False, name, 'bad PNG signature')
                else:
                    hdr = f.read(8)
                    if len(hdr) < 8:
                        say(False, name, 'missing IHDR')
                    else:
                        length, ctype = struct.unpack('>I4s', hdr)
                        if ctype != b'IHDR':
                            say(False, name, f'first chunk not IHDR: {ctype!r}')
                        else:
                            if length != 13:
                                say(False, name, f'IHDR length {length} unexpected')
                            else:
                                data = f.read(13)
                                if len(data) != 13:
                                    say(False, name, 'truncated IHDR data')
                                else:
                                    w, h = struct.unpack('>II', data[0:8])
                                    if w == 1024 and h == 1024:
                                        say(True, name)
                                    else:
                                        say(False, name, f'bad dims {w}x{h}')
except Exception as e:
    say(False, name, f'exception {e}')

# Test 2: README contains make.fun link and three badge image links
name = 'README badges'
try:
    with open(README, 'r', encoding='utf-8') as f:
        txt = f.read()
    ok_link = 'make.fun' in txt
    # look for three badge image links (simple heuristic: three occurrences of "badge/"
    badge_count = txt.count('badge/')
    if not ok_link:
        say(False, name, 'make.fun not present')
    elif badge_count < 3:
        say(False, name, f'badge count {badge_count} < 3')
    else:
        say(True, name)
except Exception as e:
    say(False, name, f'exception {e}')

# Test 3: LICENSE contains MIT License
name = 'LICENSE is MIT'
try:
    if not os.path.exists(LICENSE):
        say(False, name, 'missing LICENSE')
    else:
        with open(LICENSE, 'r', encoding='utf-8', errors='ignore') as f:
            head = f.read(200)
        if 'MIT License' in head or head.strip().startswith('MIT'):
            say(True, name)
        else:
            say(False, name, 'MIT not found in header')
except Exception as e:
    say(False, name, f'exception {e}')

# Test 4: main.py compiles with py_compile and --help exits 0
name = 'main.py compiles and help'
try:
    py_compile.compile(MAIN_PY, doraise=True)
    # run help
    p = subprocess.run(['python3', MAIN_PY, '--help'], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if p.returncode == 0:
        say(True, name)
    else:
        say(False, name, f'help exit code {p.returncode}, stderr: {p.stderr.decode()[:200]}')
except py_compile.PyCompileError as e:
    say(False, name, f'compile error: {e}')
except Exception as e:
    say(False, name, f'exception: {e}')

# Test 5: tools/compose.py compiles
name = 'tools/compose.py compiles'
try:
    py_compile.compile(COMPOSE, doraise=True)
    say(True, name)
except py_compile.PyCompileError as e:
    say(False, name, f'compile error: {e}')
except Exception as e:
    say(False, name, f'exception: {e}')

# Summary
print('\nSummary:')
failed = [i for i,ok in enumerate(results) if not ok]
if not failed:
    print('All tests PASS')
    sys.exit(0)
else:
    print(f'{len(failed)} test(s) FAILED')
    sys.exit(1)
