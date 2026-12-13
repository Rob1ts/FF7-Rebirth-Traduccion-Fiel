import json, os, subprocess, sys

d = r'F:\Opencode Projects\ff7rebirth-es\work\batches\Resident_TxtRes'
work = r'F:\Opencode Projects\ff7rebirth-es\work'
for arg in sys.argv[1:]:
    n = int(arg)
    p = subprocess.run([sys.executable, os.path.join(work, 'build_batch.py'), arg], capture_output=True, text=True)
    if p.returncode != 0:
        print(f'b{n:03d} FAILED: {p.stdout.strip()} {p.stderr.strip()}')
        continue
    out = os.path.join(d, f'b{n:03d}_out.json')
    if not os.path.exists(out):
        print(f'b{n:03d} FAILED: no output')
        continue
    c = subprocess.run([sys.executable, os.path.join(work, 'check_batches.py'), str(n), str(n)], capture_output=True, text=True)
    res = c.stdout.strip()
    if res.endswith('PENDING 0'):
        print(f'b{n:03d} OK')
    else:
        print(f'b{n:03d} CHECK: {res}')
