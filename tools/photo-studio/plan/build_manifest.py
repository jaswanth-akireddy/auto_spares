import json, os, sys
from collections import defaultdict
sys.path.insert(0, '/home/claude/photos/plan')
m = json.load(open('/home/claude/photos/plan/manifest_modes.json'))
jobs = json.load(open('/home/claude/photos/plan/jobs_sorted.json'))
OUT = '/home/claude/photos/out'
jid = {j['id']: j for j in jobs}
derived = defaultdict(list)
for j in jobs:
    if len(j['id']) == 5:
        derived[j['id'][:4]].append(j['id'])
byp = defaultdict(list)
for e in m:
    byp[e['pid']].append(e)
products, missing, empty = [], [], []
for pid, es in byp.items():
    es.sort(key=lambda e: e['pos'])
    imgs, seen = [], set()
    for e in es:
        n = e['n']
        ids = []
        if n in jid:
            ids.append(n)
        ids += sorted(derived.get(n, []))
        for k, i in enumerate(ids):
            if i in seen:
                continue
            if not os.path.exists(f'{OUT}/{i}.jpg'):
                missing.append(i); continue
            seen.add(i)
            imgs.append({'id': i, 'vids': e['vids'] if k == 0 else []})
    if not imgs:
        empty.append(es[0]['h']); continue
    products.append({'pid': pid, 'h': es[0]['h'], 'images': imgs})
json.dump({'v': 1, 'products': products}, open('/home/claude/photos/plan/manifest.json', 'w'), separators=(',', ':'))
print('products', len(products), 'images', sum(len(p['images']) for p in products), 'missing outputs', len(set(missing)), 'empty products', empty)
