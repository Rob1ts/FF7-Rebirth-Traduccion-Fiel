import os

d = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'batches', 'Resident_TxtRes')
ins = sorted(f[:-8] for f in os.listdir(d) if f.endswith('_in.json'))
outs = {f[:-9] for f in os.listdir(d) if f.endswith('_out.json')}
pending = [b for b in ins if b not in outs]
print('pending:', len(pending))
# group into ranges
ranges = []
for b in pending:
    n = int(b[1:])
    if ranges and n == ranges[-1][1] + 1:
        ranges[-1][1] = n
    else:
        ranges.append([n, n])
print(', '.join(f'b{a:03d}-b{z:03d}' for a, z in ranges))
