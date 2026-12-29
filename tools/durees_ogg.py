#!/usr/bin/env python3
import subprocess, struct, sys
ROOT = '/home/user/PMDO-Destiny'
def duree(path):
    raw = subprocess.check_output(['git', 'show', f'HEAD:{path}'], cwd=ROOT, timeout=60)
    sr = None; granule = 0; i = 0
    while True:
        j = raw.find(b'OggS', i)
        if j < 0 or j + 27 > len(raw): break
        g = struct.unpack_from('<q', raw, j+6)[0]
        if g > 0: granule = max(granule, g)
        nseg = raw[j+26]
        seg = raw[j+27:j+27+nseg]
        total = sum(seg)
        start = j + 27 + nseg
        chunk = raw[start:start+total]
        if sr is None and chunk[:7] == b'\x01vorbis' and len(chunk) >= 16:
            sr = struct.unpack_from('<I', chunk, 12)[0]
        i = start + total
    return granule / sr if sr else None
for f in sys.argv[1:]:
    print(f, duree(f))
